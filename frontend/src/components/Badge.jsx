export default function Badge({ text, color }) {
  return (
    <span className="tag" style={{ background: color + "1A", color }}>
      {text}
    </span>
  );
}
