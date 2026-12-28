import { useState } from "react";
import { useApi } from "../api.js";
import ErrorMessage from "./ErrorMessage.jsx";
import Field from "./Field.jsx";
import Loader from "./Loader.jsx";

const EMPTY = {
  country: "Pakistan", make: "", model: "", year: "", mileage_km: "", fuel_type: "", transmission: "",
  engine_cc: "", city: "", color: "",
};
const REQUIRED = {
  country: "Country", make: "Make", model: "Model", year: "Year", mileage_km: "Mileage", fuel_type: "Fuel type",
  transmission: "Transmission",
};

// "90,000" and "90 000" are fine; anything that is not a number becomes NaN.
const toNumber = (text) => Number(text.replace(/[,\s]/g, ""));

// Check the form in the browser. The backend checks everything again.
function validate(car, options) {
  const errors = {};
  for (const [field, label] of Object.entries(REQUIRED)) {
    if (car[field].trim() === "") errors[field] = `${label} is required.`;
  }
  const checkNumber = (field, label, min, max) => {
    if (car[field].trim() === "") return;
    const number = toNumber(car[field]);
    if (Number.isNaN(number)) errors[field] = `${label} must be a number.`;
    else if (field === "year" && !Number.isInteger(number)) errors[field] = "Year must be a whole number.";
    else if (number < min || number > max) {
      const show = (value) => (field === "year" ? value : value.toLocaleString("en-US"));
      errors[field] = `${label} must be between ${show(min)} and ${show(max)}.`;
    }
  };
  checkNumber("year", "Year", options.min_year, options.max_year);
  checkNumber("mileage_km", "Mileage", 0, options.max_mileage_km);
  checkNumber("engine_cc", "Engine size", options.min_engine_cc, options.max_engine_cc);
  return errors;
}

export default function CarForm({ onSubmit, loading, serverErrors = {}, buttonText }) {
  const { data: options, error, reload } = useApi("/api/options");
  const [car, setCar] = useState(EMPTY);
  const [errors, setErrors] = useState({});

  if (error) return <ErrorMessage message={error.message} onRetry={reload} />;
  if (!options) return <Loader text="Loading the form" />;

  function change(field, value) {
    const next = { ...car, [field]: value };
    if (field === "make") next.model = ""; // each make has its own models
    if (field === "country") next.city = ""; // each country has its own cities
    setCar(next);
    setErrors({ ...errors, [field]: undefined });
  }

  function submit(event) {
    event.preventDefault();
    const found = validate(car, options);
    setErrors(found);
    const firstWrong = Object.keys(EMPTY).find((field) => found[field]);
    if (firstWrong) {
      document.getElementById(firstWrong)?.focus();
      return;
    }
    onSubmit({
      ...car,
      year: toNumber(car.year),
      mileage_km: toNumber(car.mileage_km),
      engine_cc: car.engine_cc.trim() === "" ? null : toNumber(car.engine_cc),
      city: car.city || null,
      color: car.color || null,
    });
  }

  const field = (name, label, extra) => (
    <Field name={name} label={label} value={car[name]} onChange={change} error={errors[name] || serverErrors[name]}
      required={name in REQUIRED} {...extra} />
  );

  return (
    <form className="card" onSubmit={submit} noValidate>
      <p className="muted">Fields marked <span className="required">*</span> are required.</p>
      <div className="form-grid">
        {field("country", "Country", { options: options.countries })}
        {field("city", "City", { options: options.cities_by_country[car.country] || [] })}
        {field("make", "Make", { options: options.makes })}
        {field("model", "Model", { options: options.models_by_make[car.make] || [], disabled: !car.make })}
        {field("year", "Year", { hint: `${options.min_year} to ${options.max_year}` })}
        {field("mileage_km", "Mileage (km)", { hint: "For example 90,000" })}
        {field("fuel_type", "Fuel type", { options: options.fuel_types })}
        {field("transmission", "Transmission", { options: options.transmissions })}
        {field("engine_cc", "Engine size (cc)", { hint: "For example 1800" })}
        {field("color", "Colour", { options: options.colors })}
      </div>
      <button className="button" disabled={loading}>{loading ? "Please wait…" : buttonText}</button>
    </form>
  );
}
