import { lazy, Suspense } from "react";
import { Link, Route, Routes } from "react-router-dom";
import Footer from "./components/Footer.jsx";
import Loader from "./components/Loader.jsx";
import Navbar from "./components/Navbar.jsx";
import About from "./pages/About.jsx";
import Home from "./pages/Home.jsx";
import PriceEstimator from "./pages/PriceEstimator.jsx";

// The two chart pages need the big Recharts library, so they are downloaded only when opened.
const Depreciation = lazy(() => import("./pages/Depreciation.jsx"));
const MarketInsights = lazy(() => import("./pages/MarketInsights.jsx"));

function NotFound() {
  return (
    <>
      <h1>Page not found</h1>
      <p>This page does not exist. <Link to="/">Go to the home page</Link>.</p>
    </>
  );
}

export default function App() {
  return (
    <>
      <Navbar />
      <main className="container">
        <Suspense fallback={<Loader text="Loading page" />}>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/estimate" element={<PriceEstimator />} />
            <Route path="/depreciation" element={<Depreciation />} />
            <Route path="/insights" element={<MarketInsights />} />
            <Route path="/about" element={<About />} />
            <Route path="*" element={<NotFound />} />
          </Routes>
        </Suspense>
      </main>
      <Footer />
    </>
  );
}
