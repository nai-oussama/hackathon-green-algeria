import { StrictMode, Suspense, lazy } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Route, Routes } from "react-router";
import "./index.css";
import { LangProvider } from "./lib/lang";
import { SiteLayout } from "./components/site/Site";
import ConnectionGate from "./components/ConnectionGate";

// The map app (Leaflet, data) and the public pages are loaded on demand.
const App = lazy(() => import("./App.jsx"));
const page = (name) => lazy(() => import("./pages/Pages.jsx").then((m) => ({ default: m[name] })));
const Landing = page("Landing");
const About = page("About");
const Methodology = page("Methodology");
const DataSources = page("DataSources");
const UseCases = page("UseCases");
const ApiDocs = page("ApiDocs");
const Faq = page("Faq");
const NotFound = page("NotFound");

function Loading() {
  return (
    <div className="grid min-h-[60vh] place-items-center" role="status" aria-label="Loading">
      <span className="h-8 w-8 animate-spin rounded-full border-4 border-track border-t-secondary" />
    </div>
  );
}

createRoot(document.getElementById("root")).render(
  <StrictMode>
    <LangProvider>
      <ConnectionGate>
      <BrowserRouter>
        <Suspense fallback={<Loading />}>
          <Routes>
            <Route path="/app" element={<App />} />
            <Route element={<SiteLayout />}>
              <Route index element={<Landing />} />
              <Route path="about" element={<About />} />
              <Route path="methodology" element={<Methodology />} />
              <Route path="data" element={<DataSources />} />
              <Route path="use-cases" element={<UseCases />} />
              <Route path="api-docs" element={<ApiDocs />} />
              <Route path="faq" element={<Faq />} />
              <Route path="*" element={<NotFound />} />
            </Route>
          </Routes>
        </Suspense>
      </BrowserRouter>
      </ConnectionGate>
    </LangProvider>
  </StrictMode>
);
