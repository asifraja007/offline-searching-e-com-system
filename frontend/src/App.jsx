import { useEffect, useMemo, useRef, useState } from "react";
import Background3D from "./Background3D.jsx";
import {
  BrainIcon,
  CategoryIcon,
  ClockIcon,
  CpuIcon,
  GridIcon,
  LayersIcon,
  SearchIcon,
  ShieldIcon,
  ShoppingBagIcon,
  SparklesIcon,
  StarIcon,
  TagIcon,
  TargetIcon,
  XIcon,
  ZapIcon,
} from "./Icons.jsx";

const API_BASE = import.meta.env.VITE_API_BASE || "";
const DEBOUNCE_MS = 300;

const QUICK_SEARCHES = [
  { label: "Nike shoes", query: "nike shoes", icon: "shoe" },
  { label: "Samsung phone", query: "samsng phone", icon: "phone" },
  { label: "Laptop bag", query: "laptop bag", icon: "bag" },
  { label: "Wireless headphones", query: "wireless headphones", icon: "audio" },
];

function formatPrice(value) {
  return new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR" }).format(value);
}

function ScoreBadge({ icon: Icon, label, value, accent }) {
  return (
    <span className={`score-badge score-badge--${accent}`}>
      <Icon size={14} />
      <span className="score-badge__label">{label}</span>
      <span className="score-badge__value">{value.toFixed(2)}</span>
    </span>
  );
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
    <>
      <Background3D />
      <div className="app-shell">
        <nav className="top-nav glass-panel">
          <div className="brand">
            <div className="brand__icon">
              <SparklesIcon size={22} />
            </div>
            <div>
              <span className="brand__name">NexusSearch</span>
              <span className="brand__tag">Offline AI</span>
            </div>
          </div>
          <div className="nav-pills">
            <span className="nav-pill">
              <ShieldIcon size={15} />
              No cloud
            </span>
            <span className="nav-pill">
              <CpuIcon size={15} />
              MiniLM
            </span>
            <span className="nav-pill">
              <ZapIcon size={15} />
              Real-time
            </span>
          </div>
        </nav>

        <main className="page">
          <header className="hero glass-panel">
            <p className="eyebrow">
              <SparklesIcon size={14} />
              Offline intelligent search
            </p>
            <h1>
              Discover products with
              <span className="gradient-text"> 3D-smart</span> precision
            </h1>
            <p className="lede">
              Fuzzy matching recovers typos. A local MiniLM model understands intent. Fully offline at runtime — no
              cloud APIs required.
            </p>

            <div className="feature-row">
              <div className="feature-chip">
                <TargetIcon size={16} />
                Exact match
              </div>
              <div className="feature-chip">
                <LayersIcon size={16} />
                Fuzzy ranking
              </div>
              <div className="feature-chip">
                <BrainIcon size={16} />
                Semantic AI
              </div>
              <div className="feature-chip">
                <GridIcon size={16} />
                5,500 products
              </div>
            </div>
          </header>

          <section className="search-section glass-panel">
            <div className="search-wrap">
              <div className="search-input-row">
                <SearchIcon size={22} className="search-icon" />
                <input
                  ref={inputRef}
                  value={query}
                  onChange={(event) => {
                    setQuery(event.target.value);
                    setSelected(null);
                  }}
                  onKeyDown={onKeyDown}
                  onFocus={() => suggestions.length && setOpen(true)}
                  placeholder="Try: nik shose, something to carry my laptop…"
                  aria-label="Search products"
                  aria-expanded={open}
                  aria-controls="suggestions"
                />
                {loading && <span className="search-spinner" aria-label="Searching" />}
                {query && !loading && (
                  <button
                    type="button"
                    className="clear-btn"
                    onClick={() => {
                      setQuery("");
                      setSelected(null);
                      setResults([]);
                      inputRef.current?.focus();
                    }}
                    aria-label="Clear search"
                  >
                    <XIcon size={16} />
                  </button>
                )}
              </div>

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
                      <div className="dropdown__icon">
                        <CategoryIcon category={product.category} size={18} />
                      </div>
                      <div className="dropdown__body">
                        <strong>{product.name}</strong>
                        <span>
                          <TagIcon size={12} />
                          {product.brand} · {product.category}
                        </span>
                      </div>
                      <span className="dropdown__price">{formatPrice(product.price)}</span>
                    </li>
                  ))}
                </ul>
              )}
            </div>

            <div className="quick-searches">
              <span className="quick-label">
                <ZapIcon size={14} />
                Quick try
              </span>
              {QUICK_SEARCHES.map((item) => (
                <button
                  key={item.query}
                  type="button"
                  className="quick-btn"
                  onClick={() => {
                    setQuery(item.query);
                    setSelected(null);
                    inputRef.current?.focus();
                  }}
                >
                  <CategoryIcon
                    category={
                      item.icon === "shoe"
                        ? "shoes"
                        : item.icon === "phone"
                          ? "phone"
                          : item.icon === "bag"
                            ? "bag"
                            : "headphones"
                    }
                    size={14}
                  />
                  {item.label}
                </button>
              ))}
            </div>
          </section>

          <div className="status-bar">
            {loading && (
              <p className="status-item status-item--loading">
                <span className="pulse-dot" />
                Searching the catalog…
              </p>
            )}
            {error && (
              <p className="status-item status-item--error">
                <XIcon size={16} />
                {error}
              </p>
            )}
            {!loading && !error && query.trim() && results.length === 0 && (
              <p className="status-item">
                <SearchIcon size={16} />
                No suitable products found for “{query.trim()}”.
              </p>
            )}
            {!loading && results.length > 0 && (
              <p className="status-item status-item--success">
                <StarIcon size={16} />
                {results.length} results
                {tookMs != null && (
                  <span className="status-timing">
                    <ClockIcon size={14} />
                    {tookMs} ms
                  </span>
                )}
              </p>
            )}
          </div>

          {results.length > 0 && (
            <section className="grid">
              {results.map((product, rank) => (
                <article
                  key={product.id}
                  className={`card glass-panel ${selected?.id === product.id ? "card--selected" : ""}`}
                  onClick={() => setSelected(product)}
                >
                  <div className="card__rank">#{rank + 1}</div>
                  <div className="card__media">
                    <img src={product.image_url} alt="" />
                    <div className="card__category-badge">
                      <CategoryIcon category={product.category} size={14} />
                    </div>
                  </div>
                  <div className="card__body">
                    <h2>{product.name}</h2>
                    <p className="card__meta">
                      <TagIcon size={13} />
                      {product.brand}
                      <span className="dot">·</span>
                      {product.category}
                    </p>
                    <p className="price">
                      <ShoppingBagIcon size={14} />
                      {formatPrice(product.price)}
                    </p>
                    {product.scores && (
                      <div className="score-row">
                        <ScoreBadge icon={StarIcon} label="Final" value={product.scores.final} accent="final" />
                        <ScoreBadge icon={TargetIcon} label="Fuzzy" value={product.scores.fuzzy} accent="fuzzy" />
                        <ScoreBadge icon={BrainIcon} label="Semantic" value={product.scores.semantic} accent="semantic" />
                      </div>
                    )}
                  </div>
                </article>
              ))}
            </section>
          )}
        </main>

        {selected && (
          <aside className="detail-panel glass-panel">
            <div className="detail-panel__header">
              <div className="detail-panel__title">
                <SparklesIcon size={18} />
                <h3>Product details</h3>
              </div>
              <button type="button" className="detail-close" onClick={() => setSelected(null)} aria-label="Close">
                <XIcon size={18} />
              </button>
            </div>
            <div className="detail-panel__hero">
              <img src={selected.image_url} alt="" />
              <div className="detail-panel__hero-icon">
                <CategoryIcon category={selected.category} size={28} />
              </div>
            </div>
            <h4>{selected.name}</h4>
            <p className="detail-desc">{selected.description}</p>
            <div className="detail-meta">
              <span>
                <TagIcon size={14} />
                SKU {selected.sku}
              </span>
              <span>
                <ShoppingBagIcon size={14} />
                {formatPrice(selected.price)}
              </span>
            </div>
            {selected.tags?.length > 0 && (
              <div className="tag-cloud">
                {selected.tags.slice(0, 8).map((tag) => (
                  <span key={tag} className="tag-pill">
                    <TagIcon size={11} />
                    {tag}
                  </span>
                ))}
              </div>
            )}
            {selected.scores && (
              <div className="detail-scores">
                <ScoreBadge icon={StarIcon} label="Final" value={selected.scores.final} accent="final" />
                <ScoreBadge icon={TargetIcon} label="Exact" value={selected.scores.exact} accent="exact" />
                <ScoreBadge icon={LayersIcon} label="Prefix" value={selected.scores.prefix} accent="prefix" />
                <ScoreBadge icon={TargetIcon} label="Fuzzy" value={selected.scores.fuzzy} accent="fuzzy" />
                <ScoreBadge icon={BrainIcon} label="Semantic" value={selected.scores.semantic} accent="semantic" />
              </div>
            )}
          </aside>
        )}
      </div>
    </>
  );
}