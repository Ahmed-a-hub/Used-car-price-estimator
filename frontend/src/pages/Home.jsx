import { Link } from "react-router-dom";
import { useApi } from "../api.js";
import ErrorMessage from "../components/ErrorMessage.jsx";
import Loader from "../components/Loader.jsx";

const FEATURES = [
  ["/estimate", "Price Estimator", "Enter a car's details and get an estimated asking price, a price range and clear warnings."],
  ["/depreciation", "Depreciation", "See how much value the same car may lose over the next 5 years."],
  ["/insights", "Market Insights", "Explore prices by make, age, fuel and gearbox, and the most listed cars and cities."],
];

export default function Home() {
  const { data, error, reload } = useApi("/api/insights");

  return (
    <>
      <h1>What is a fair price for a used car?</h1>
      <p className="lead">
        This app estimates the asking price of a used car in Pakistan or the UAE. It learned from real online ads, and
        it tells you when an estimate should not be trusted.
      </p>
      <p><Link className="button" to="/estimate">Estimate a price</Link></p>

      <div className="card-grid">
        {FEATURES.map(([path, title, text]) => (
          <Link key={path} to={path} className="card feature">
            <h2>{title}</h2>
            <p>{text}</p>
          </Link>
        ))}
      </div>

      <h2>Key numbers</h2>
      {error && <ErrorMessage message={error.message} onRetry={reload} />}
      {!data && !error && <Loader text="Loading the numbers" />}
      {data && (
        <dl className="card-grid stats">
          <Stat value={data.total_ads} label="cleaned used-car ads" />
          <Stat value={data.ads_per_source.length}
            label={`sources: ${data.ads_per_source.map((source) => `${source.name} (${source.ads})`).join(", ")}`} />
          <Stat value={`${data.model.mae_lakh} lakh`}
            label={`average error (MAE) on ${data.model.test_rows} test cars, R² ${data.model.r2.toFixed(2)}`} />
        </dl>
      )}
      <p className="muted">This is a student project with a small dataset. <Link to="/about">Read about the data and its limitations</Link>.</p>
    </>
  );
}

function Stat({ value, label }) {
  return (
    <div className="card stat">
      <dt>{label}</dt>
      <dd>{value}</dd>
    </div>
  );
}
