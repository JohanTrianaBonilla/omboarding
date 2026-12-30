import Icon from "./Icon";

// 1 … 4 [5] 6 … 17
const visiblePages = (page, pages) => {
  const near = [1, page - 1, page, page + 1, pages].filter((n) => n >= 1 && n <= pages);
  return [...new Set(near)].flatMap((n, i, list) => (i > 0 && n - list[i - 1] > 1 ? [`gap-${n}`, n] : [n]));
};

export default function Pagination({ page, pages, onChange }) {
  if (pages <= 1) return null;

  return (
    <nav className="pagination" aria-label="Páginas">
      <button className="btn ghost small" disabled={page === 1} onClick={() => onChange(page - 1)} aria-label="Página anterior">
        <Icon name="back" />
      </button>
      {visiblePages(page, pages).map((n) =>
        typeof n === "string" ? (
          <span key={n}>…</span>
        ) : (
          <button
            key={n}
            className={`btn small ${n === page ? "" : "ghost"}`}
            aria-current={n === page ? "page" : undefined}
            aria-label={`Página ${n}`}
            onClick={() => onChange(n)}
          >
            {n}
          </button>
        )
      )}
      <button className="btn ghost small" disabled={page === pages} onClick={() => onChange(page + 1)} aria-label="Página siguiente">
        <Icon name="arrow" />
      </button>
    </nav>
  );
}
