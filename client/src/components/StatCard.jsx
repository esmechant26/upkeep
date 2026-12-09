export default function StatCard({ label, value, description, variant = "default" }) {
  return (
    <article className={`stat-card stat-${variant}`}>
      <p className="stat-label">{label}</p>

      <p className="stat-value">{value}</p>

      {description && <p className="stat-description">{description}</p>}
    </article>
  );
}
