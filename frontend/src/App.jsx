import { useEffect, useMemo, useRef, useState } from "react";

const API_BASE = import.meta.env.VITE_API_BASE || "";
const DEBOUNCE_MS = 300;

function formatPrice(value) {
  return new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" }).format(value);
}

export default function App() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState([]);
  const [tookMs, setTookMs] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [open, setOpen] = useState(false);
  const [activeIndex, setActiveIndex] = useState(-1);
  const [selected, setSelected] = useState(null);
  const requestId = useRef(0);
  const abortRef = useRef(null);
  const inputRef = useRef(null);

  const suggestions = useMemo(() => results.slice(0, 8), [results]);

  useEffect(() => {
    const trimmed = query.trim();
    if (!trimmed) {
      setResults([]);
      setTookMs(null);
      setError("");
      setLoading(false);
      setOpen(false);
      return undefined;
    }

    const handle = setTimeout(async () => {
      if (abortRef.current) {
        abortRef.current.abort();
      }
      const controller = new AbortController();
      abortRef.current = controller;
      const currentId = requestId.current + 1;
      requestId.current = currentId;
      setLoading(true);
      setError("");
      try {
        const response = await fetch(`${API_BASE}/search?q=${encodeURIComponent(trimmed)}&limit=10`, {
          signal: controller.signal,
        });
        if (!response.ok) {
          throw new Error(`Search failed (${response.status})`);
        }
        const data = await response.json();
        if (currentId !== requestId.current) {
          return;
        }
        setResults(data.results || []);
        setTookMs(data.took_ms);
        setOpen(true);
        setActiveIndex(-1);
      } catch (err) {
        if (err.name === "AbortError") {
          return;
        }
        if (currentId !== requestId.current) {
          return;
        }
        setError(err.message || "Unable to search");
        setResults([]);
      } finally {
        if (currentId === requestId.current) {
          setLoading(false);
        }
      }
    }, DEBOUNCE_MS);

    return () => clearTimeout(handle);
  }, [query]);

  function chooseProduct(product) {
    setSelected(product);
    setQuery(product.name);
    setOpen(false);
  }

  function onKeyDown(event) {
    if (!open && ["ArrowDown", "ArrowUp"].includes(event.key) && suggestions.length) {
      setOpen(true);
    }
    if (event.key === "ArrowDown") {
      event.preventDefault();
      setActiveIndex((index) => Math.min(index + 1, suggestions.length - 1));
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      setActiveIndex((index) => Math.max(index - 1, 0));
    } else if (event.key === "Enter") {
      if (activeIndex >= 0 && suggestions[activeIndex]) {
        event.preventDefault();
        chooseProduct(suggestions[activeIndex]);
      }
    } else if (event.key === "Escape") {
      setOpen(false);
      setActiveIndex(-1);
    }
  }

  return (
    <main className="page">
      <header>
        <p className="eyebrow">Offline intelligent search</p>
        <h1>Find products by name, typo, or meaning</h1>
        <p className="lede">
          Fuzzy matching recovers spelling mistakes. A local MiniLM model recovers intent. No internet is required at runtime.
        </p>
      </header>

      <div className="search-wrap">
        <input
          ref={inputRef}
          value={query}
          onChange={(event) => {
            setQuery(event.target.value);
            setSelected(null);
          }}
          onKeyDown={onKeyDown}
          onFocus={() => suggestions.length && setOpen(true)}
          placeholder="Try: nik shose, something to carry my laptop"
          aria-label="Search products"
          aria-expanded={open}
          aria-controls="suggestions"
        />
        {open && suggestions.length > 0 && (
          <ul id="suggestions" className="dropdown" role="listbox">
            {suggestions.map((product, index) => (
              <li
                key={product.id}
                role="option"
                aria-selected={index === activeIndex}
                className={index === activeIndex ? "active" : ""}
                onMouseDown={() => chooseProduct(product)}
              >
                <strong>{product.name}</strong>
                <span>
                  {product.brand} · {product.category}
                </span>
              </li>
            ))}
          </ul>
        )}
      </div>

      <div className="status">
        {loading && <p>Searching…</p>}
        {error && <p className="error">{error}</p>}
        {!loading && !error && query.trim() && results.length === 0 && (
          <p>No suitable products found for “{query.trim()}”.</p>
        )}
        {!loading && results.length > 0 && (
          <p>
            {results.length} results{tookMs != null ? ` in ${tookMs} ms` : ""}
          </p>
        )}
      </div>

      <section className="grid">
        {results.map((product) => (
          <article key={product.id} className="card" onClick={() => setSelected(product)}>
            <img src={product.image_url} alt="" />
            <div>
              <h2>{product.name}</h2>
              <p>
                {product.brand} · {product.category}
              </p>
              <p className="price">{formatPrice(product.price)}</p>
              {product.scores && (
                <p className="scores">
                  final {product.scores.final.toFixed(2)} · fuzzy {product.scores.fuzzy.toFixed(2)} · semantic{" "}
                  {product.scores.semantic.toFixed(2)}
                </p>
              )}
            </div>
          </article>
        ))}
      </section>

      {selected && (
        <aside className="detail">
          <h3>Selected product</h3>
          <p>
            <strong>{selected.name}</strong>
          </p>
          <p>{selected.description}</p>
          <p>
            SKU {selected.sku} · {formatPrice(selected.price)}
          </p>
        </aside>
      )}
    </main>
  );
}
