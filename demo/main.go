// Command gazette-demo is a small public front for a private gazette server:
// one page with autocomplete, and a limited proxy for /api and /reverse.
package main

import (
	_ "embed"
	"flag"
	"io"
	"log"
	"net/http"
	"net/url"
	"strconv"
	"time"
)

//go:embed index.html
var page []byte

const (
	maxQuery   = 120 // characters
	maxResults = 8
	maxBusy    = 6 // requests sent to gazette at once
)

func main() {
	listen := flag.String("listen", "127.0.0.1:2380", "address to serve the page on")
	upstream := flag.String("gazette", "http://127.0.0.1:2322", "gazette server")
	flag.Parse()

	client := &http.Client{Timeout: 10 * time.Second}
	busy := make(chan struct{}, maxBusy)

	// Only the listed parameters reach gazette, with bounded sizes.
	proxy := func(path string, keep []string) http.HandlerFunc {
		return func(w http.ResponseWriter, r *http.Request) {
			in, out := r.URL.Query(), url.Values{}
			for _, k := range keep {
				v := in.Get(k)
				if len([]rune(v)) > maxQuery {
					http.Error(w, "query too long", http.StatusBadRequest)
					return
				}
				if v != "" {
					out.Set(k, v)
				}
			}
			if n, err := strconv.Atoi(in.Get("limit")); err != nil || n < 1 || n > maxResults {
				out.Set("limit", strconv.Itoa(maxResults))
			} else {
				out.Set("limit", strconv.Itoa(n))
			}
			select {
			case busy <- struct{}{}:
				defer func() { <-busy }()
			case <-r.Context().Done():
				return
			}
			req, err := http.NewRequestWithContext(r.Context(), http.MethodGet, *upstream+path+"?"+out.Encode(), nil)
			if err != nil {
				http.Error(w, "bad request", http.StatusBadRequest)
				return
			}
			res, err := client.Do(req)
			if err != nil {
				log.Print(path, ": ", err.(*url.Error).Err) // never log what was typed
				http.Error(w, "geocoder unreachable", http.StatusBadGateway)
				return
			}
			defer res.Body.Close()
			w.Header().Set("Content-Type", "application/json; charset=utf-8")
			if t := res.Header.Get("Server-Timing"); t != "" {
				w.Header().Set("Server-Timing", t)
			}
			w.WriteHeader(res.StatusCode)
			io.Copy(w, io.LimitReader(res.Body, 1<<20))
		}
	}

	mux := http.NewServeMux()
	mux.HandleFunc("GET /api", proxy("/api", []string{"q", "lang", "lat", "lon"}))
	mux.HandleFunc("GET /reverse", proxy("/reverse", []string{"lat", "lon", "lang"}))
	mux.HandleFunc("GET /{$}", func(w http.ResponseWriter, _ *http.Request) {
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		w.Write(page)
	})

	srv := &http.Server{
		Addr:              *listen,
		Handler:           mux,
		ReadHeaderTimeout: 5 * time.Second,
		ReadTimeout:       10 * time.Second,
		WriteTimeout:      20 * time.Second,
		IdleTimeout:       60 * time.Second,
		MaxHeaderBytes:    8 << 10,
	}
	log.Printf("serving on %s, gazette at %s", *listen, *upstream)
	log.Fatal(srv.ListenAndServe())
}
