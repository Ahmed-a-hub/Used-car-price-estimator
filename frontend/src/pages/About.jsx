import { useApi } from "../api.js";
import ErrorMessage from "../components/ErrorMessage.jsx";
import Loader from "../components/Loader.jsx";
import { TEAM } from "../team.js";

const FEATURE_NAMES = {
  car_age: "car age", mileage_km: "mileage", mileage_per_year: "mileage per year", engine_cc: "engine size",
  country: "country", make: "make", model: "model", fuel_type: "fuel type", transmission: "gearbox", city: "city",
  color: "colour",
};

export default function About() {
  const { data, error, reload } = useApi("/api/insights");

  return (
    <article className="about">
      <h1>Data &amp; Limitations</h1>
      <p className="lead">Where our data comes from, how the model works and when you should not trust it.</p>

      {error && <ErrorMessage message={error.message} onRetry={reload} />}
      {!data && !error && <Loader text="Loading the details" />}
      {data && (
        <>
          <section className="card">
            <h2>Where the data came from</h2>
            <p>We collected <strong>{data.total_ads} used-car ads</strong> in {data.ad_dates.scraped} and cleaned them.</p>
            <ul>
              {data.ads_per_source.map((source) => (
                <li key={source.name}><strong>{source.name}</strong> ({source.country}): {source.ads} ads</li>
              ))}
            </ul>
            <p>
              Our first plan was PakWheels and OLX. We did not use them: PakWheels forbids automated collection in its
              terms, and OLX refused our scraper. We followed robots.txt, waited between requests, and stopped when
              CarSwitch stopped answering.
            </p>
            <p>
              We stored no personal data: no seller names, phone numbers, emails or profile links. The CarSwitch ads were
              posted from {data.ad_dates.first} to {data.ad_dates.last}. Motors.pk does not show ad dates.
            </p>
          </section>

          <section className="card">
            <h2>How the model works</h2>
            <p>
              We compared four models, and tuned <strong>{data.model.name} Regression</strong> had the lowest error. It
              gives each car detail a weight, adds the weights together and turns the total into a price. It learned the
              weights from {data.model.train_rows} ads.
            </p>
            <ul>
              <li><strong>Average error (MAE): {data.model.mae_lakh} lakh PKR</strong> on {data.model.test_rows} cars it had never seen.</li>
              <li><strong>R²: {data.model.r2}</strong>. The model explains about {Math.round(data.model.r2 * 100)}% of the price differences in those cars.</li>
              <li>Typical (median) error: {data.model.median_pct_error}% of the price. Average: {data.model.mape_pct}%.</li>
            </ul>
            <p>It uses: {data.model.features.map((name) => FEATURE_NAMES[name] || name).join(", ")}.</p>
          </section>

          <section className="card">
            <h2>Limitations: when not to trust a prediction</h2>
            <ul>
              <li><strong>Rare models:</strong> fewer than 5 ads of the same model in our training data.</li>
              <li><strong>Luxury and imported cars:</strong> few examples and large price differences. We do not know the import year or auction grade.</li>
              <li><strong>Cars in the UAE:</strong> only 49 ads, so the result is a rough guide.</li>
              <li><strong>Rare cities and colours:</strong> with fewer than 5 ads, one unusual car can change the estimate a lot.</li>
              <li><strong>Very old cars:</strong> their price depends on condition, which ads do not describe clearly.</li>
              <li><strong>Very high mileage:</strong> above 500,000 km the model has no examples.</li>
              <li><strong>Cheap cars:</strong> an average error of {data.model.mae_lakh} lakh is large compared with the price of a small old car.</li>
            </ul>
            <h3>Limits of the data</h3>
            <ul>
              <li>These are <strong>asking prices, not selling prices</strong>. The final price is often lower.</li>
              <li>The ads are from one short period. The model does not know about later price changes.</li>
              <li>The dataset is small. The course asks for 2,500 records, but the sites that allow collection had far fewer.</li>
              <li>Motors.pk shows mileage as a range, so we used the middle of the range. No Pakistani ad shows the engine size, so the model learned its effect from UAE cars only.</li>
            </ul>
          </section>
        </>
      )}

      <section className="card">
        <h2>Team</h2>
        <div className="table-wrap">
          <table>
            <thead><tr><th>Member</th><th>Role</th><th>Work in this part</th></tr></thead>
            <tbody>
              {TEAM.map((member) => (
                <tr key={member.roll}>
                  <td>{member.name} ({member.roll})</td>
                  <td>{member.role}</td>
                  <td>{member.work}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p>
          Course: CS4135 Data Science Technologies.{" "}
          <a href="https://github.com/Ahmed-a-hub/Used-car-price-estimator">Source code on GitHub</a>
        </p>
      </section>
    </article>
  );
}
