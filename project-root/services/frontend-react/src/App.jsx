import { BrowserRouter, Route, Routes } from "react-router-dom";

import Navbar from "./components/Navbar";
import CandidateCreate from "./pages/CandidateCreate";
import CandidateDetail from "./pages/CandidateDetail";
import CandidateEdit from "./pages/CandidateEdit";
import CandidateList from "./pages/CandidateList";
import Home from "./pages/Home";
import Insights from "./pages/Insights";
import Microfrontend from "./pages/Microfrontend";
import Search from "./pages/Search";
import UploadPDF from "./pages/UploadPDF";
import Vacancies from "./pages/Vacancies";
import VacancyDetail from "./pages/VacancyDetail";
import VacancyForm from "./pages/VacancyForm";

export default function App() {
  return (
    <BrowserRouter>
      <div className="app">
        <Navbar />
        <main className="main">
          <Routes>
            <Route path="/" element={<Home />} />
            <Route path="/candidates" element={<CandidateList />} />
            <Route path="/candidates/:id" element={<CandidateDetail />} />
            <Route path="/create" element={<CandidateCreate />} />
            <Route path="/edit/:id" element={<CandidateEdit />} />
            <Route path="/vacancies" element={<Vacancies />} />
            <Route path="/vacancies/new" element={<VacancyForm />} />
            <Route path="/vacancies/:id" element={<VacancyDetail />} />
            <Route path="/vacancies/:id/edit" element={<VacancyForm />} />
            <Route path="/search" element={<Search />} />
            <Route path="/insights" element={<Insights />} />
            <Route path="/upload" element={<UploadPDF />} />
            <Route path="/microfrontend" element={<Microfrontend />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}
