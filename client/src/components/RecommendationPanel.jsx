import { Sparkles, ArrowRight } from "lucide-react";

export default function RecommendationPanel({ onGenerate, generating = false, disabled = false }) {
  return (
    <section className="recommendation-panel">
      <div className="recommendation-eyebrow">
        <Sparkles size={18} aria-hidden="true" />
        Intelligent maintenance
      </div>

      <h2>Know what needs attention.</h2>

      <p className="recommendation-description">Build a personalized maintenance plan based on your asset details, usage and existing maintenance records.</p>

      <button type="button" className="recommendation-button" onClick={onGenerate} disabled={disabled || generating} aria-busy={generating}>
        {generating ? (
          "Generating recommendations..."
        ) : (
          <>
            Generate recommendations
            <ArrowRight size={17} aria-hidden="true" />
          </>
        )}
      </button>

      <p className="recommendation-disclaimer">Review all AI suggestions before approving them. Always follow the manufacturer's maintenance guidance.</p>
    </section>
  );
}
