import { formatCurrency, formatDate } from "../utils/formatters";

export default function AssetDetails({ asset }) {
  const details = [
    { label: "Category", value: asset.category },
    { label: "Manufacturer", value: asset.make },
    { label: "Model", value: asset.model },
    { label: "Year", value: asset.year },
    {
      label: "Purchase date",
      value: asset.purchase_date ? formatDate(asset.purchase_date) : null,
    },
    {
      label: "Purchase price",
      value: asset.purchase_price != null ? formatCurrency(asset.purchase_price) : null,
    },
  ].filter(({ value }) => value !== null && value !== undefined && value !== "");

  return (
    <section className="detail-panel">
      <h2>Asset information</h2>

      <dl className="detail-grid">
        {details.map(({ label, value }) => (
          <div className="detail-field" key={label}>
            <dt>{label}</dt>
            <dd>{value}</dd>
          </div>
        ))}
      </dl>

      {asset.usage && (
        <div className="detail-text">
          <h3>Usage</h3>
          <p>{asset.usage}</p>
        </div>
      )}

      {asset.notes && (
        <div className="detail-text">
          <h3>Notes</h3>
          <p>{asset.notes}</p>
        </div>
      )}
    </section>
  );
}
