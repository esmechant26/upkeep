import { Link } from "react-router-dom";
import { Wrench } from "lucide-react";

export default function Brand() {
  return (
    <Link to="/" className="brand" aria-label="Upkeep home">
      <span className="brand-mark">
        <Wrench size={20} strokeWidth={2} aria-hidden="true" />
      </span>

      <span>upkeep.</span>
    </Link>
  );
}
