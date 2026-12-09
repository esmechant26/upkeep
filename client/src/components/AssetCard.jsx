import { Link } from "react-router-dom";
import { ArrowUpRight } from "lucide-react";
import AssetIcon from "./AssetIcon";
import { formatDate } from "../utils/formatters";

export default function AssetCard({ asset }) {
  const subtitle = [asset.year, asset.make, asset.model].filter(Boolean).join(" ");

  return (
    <Link to={`/assets/${asset.id}`} className="asset-card-link">
      <article className="asset-card">
        <div className="asset-card-top">
          <div className="asset-icon">
            <AssetIcon category={asset.category} />
          </div>

          <ArrowUpRight size={18} className="asset-card-arrow" aria-hidden="true" />
        </div>

        <p className="category-label">{asset.category}</p>

        <h2>{asset.name}</h2>

        {subtitle && <p className="muted">{subtitle}</p>}

        {asset.usage && <p className="asset-usage">{asset.usage}</p>}

        <div className="asset-card-footer">{asset.purchase_date ? <span>Purchased {formatDate(asset.purchase_date)}</span> : <span>View asset details</span>}</div>
      </article>
    </Link>
  );
}
