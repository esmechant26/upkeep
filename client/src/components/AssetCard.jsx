import { Link } from "react-router-dom";
import { formatDate } from "../utils/formatters";

export default function AssetCard({ asset }) {
  const subtitle = [asset.year, asset.make, asset.model].filter(Boolean).join(" ");

  return (
    <Link className="asset-card-link" to={`/assets/${asset.id}`}>
      <article className="asset-card">
        <span className="category-label">{asset.category}</span>

        <h2>{asset.name}</h2>

        {subtitle && <p className="muted">{subtitle}</p>}

        {asset.usage && <p className="asset-usage">{asset.usage}</p>}

        {asset.purchase_date && <p className="muted">Purchased: {formatDate(asset.purchase_date)}</p>}

        <span className="card-link-label">View asset →</span>
      </article>
    </Link>
  );
}
