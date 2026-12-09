export default function AssetCard({ asset }) {
  const subtitle = [asset.year, asset.make, asset.model].filter(Boolean).join(" ");

  return (
    <article className="asset-card">
      <span className="category-label">{asset.category}</span>

      <h2>{asset.name}</h2>

      {subtitle && <p className="muted">{subtitle}</p>}

      {asset.usage && <p className="asset-usage">{asset.usage}</p>}

      {asset.purchase_date && <p className="muted">Purchased: {asset.purchase_date}</p>}
    </article>
  );
}
