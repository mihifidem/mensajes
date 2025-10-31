import React from "react";
import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import Home from "./pages/Home";
import MessageViewer from "./components/MessageViewer";
import MessageReply from "./components/MessageReply";
import ExpiredMessage from "./components/ExpiredMessage";

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/c/:code" element={<MessageViewer />} />
        <Route path="/reply/:code" element={<MessageReply />} />
        <Route path="/expired" element={<ExpiredMessage />} />
      </Routes>
    </Router>
  );
}

export default App;
