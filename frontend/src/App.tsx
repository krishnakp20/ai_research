import { BrowserRouter, Route, Routes } from "react-router-dom";

import { ConsultationPage } from "@/pages/ConsultationPage";
import { NewConsultationPage } from "@/pages/NewConsultationPage";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<NewConsultationPage />} />
        <Route path="/consultations/:consultationId" element={<ConsultationPage />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
