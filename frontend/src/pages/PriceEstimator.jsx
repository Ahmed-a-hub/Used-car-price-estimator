import { useCarRequest } from "../api.js";
import CarForm from "../components/CarForm.jsx";
import ErrorMessage from "../components/ErrorMessage.jsx";
import Loader from "../components/Loader.jsx";
import TrustNotes from "../components/TrustNotes.jsx";

const rupees = (value) => `PKR ${value.toLocaleString("en-US")}`;

function Result({ car, result }) {
  return (
    <section className="card">
      <h2>{car.year} {car.make} {car.model}</h2>
      <p className="big-number">{result.price_lakh.toFixed(1)} lakh</p>
      <p>{rupees(result.price_pkr)}</p>
      <p>Price range: <strong>{rupees(result.range_low_pkr)}</strong> to <strong>{rupees(result.range_high_pkr)}</strong></p>
      <TrustNotes result={result} />
      <p className="muted">
        This is an estimate based on asking prices in online ads. The range is the estimate plus or minus the model's
        average test error. We never show "High" confidence, because our dataset is small.
      </p>
    </section>
  );
}

export default function PriceEstimator() {
  const { result, car, error, loading, send } = useCarRequest("/api/predict");

  return (
    <>
      <h1>Price Estimator</h1>
      <p className="lead">Enter the details of a car to get an estimated asking price.</p>
      <div className="split">
        <CarForm onSubmit={send} loading={loading} serverErrors={error?.fields} buttonText="Estimate price" />
        <div aria-live="polite">
          {loading && <Loader text="Estimating the price" />}
          {error && <ErrorMessage message={error.message} />}
          {result && <Result car={car} result={result} />}
          {!loading && !error && !result && <p className="card muted">Your estimate will appear here.</p>}
        </div>
      </div>
    </>
  );
}
