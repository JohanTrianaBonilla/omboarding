import Icon from "./Icon";

export default function SearchBar({ value, onChange, onSubmit, loading = false }) {
  const handleSubmit = (e) => {
    e.preventDefault();
    if (value.trim()) onSubmit(value.trim());
  };

  return (
    <form className="searchbar" role="search" onSubmit={handleSubmit}>
      <input
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder="Describe a quién necesitas"
        aria-label="Describe a quién necesitas"
      />
      <button className="btn" type="submit" disabled={loading}>
        <Icon name={loading ? "loader" : "search"} className={loading ? "spin" : ""} />
        Buscar
      </button>
    </form>
  );
}
