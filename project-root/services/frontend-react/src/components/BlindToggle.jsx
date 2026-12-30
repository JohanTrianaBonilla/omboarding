export default function BlindToggle({ checked, onChange, hint }) {
  return (
    <label className="switch">
      <input type="checkbox" role="switch" checked={checked} onChange={(e) => onChange(e.target.checked)} />
      <i aria-hidden="true" />
      <span>
        <b>A ciegas</b>
        <small>{hint}</small>
      </span>
    </label>
  );
}
