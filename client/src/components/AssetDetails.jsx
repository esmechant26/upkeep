import { formatCurrency, formatDate } from "../utils/formatters";

export default function AssetDetails({ asset }) {
  const details = [
    { label: "Category", value: asset.category },
    { label: "Manufacturer", value: asset.make },
    { label: "Model", value: asset.model },
    { label: "Year", value: asset.year },
    {
      label: "Purchase date",
      value: formatDate(asset.purchase_date),
    },
    {
      label: "Purchase price",
      value: formatCurrency(asset.purchase_price),
    },
  ];

  return (
    <section className="detail-panel">
      <h2>Asset information</h2>

      <dl className="detail-grid">
        {details.map(({ label, value }) => (
          <div className="detail-field" key={label}>
            <dt>{label}</dt>
            <dd>{value ?? "Not provided"}</dd>
          </div>
        ))}
      </dl>

      <div className="detail-text">
        <h3>Usage</h3>
        <p>{asset.usage || "No usage information provided."}</p>
      </div>

      <div className="detail-text">
        <h3>Notes</h3>
        <p>{asset.notes || "No notes added."}</p>
      </div>
    </section>
  );
}
