import React, { useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { Container, Form, Button, Alert } from "react-bootstrap";
import api from "../api/api";

export default function MessageReply() {
  const { code } = useParams();
  const navigate = useNavigate();
  const [text, setText] = useState("");
  const [success, setSuccess] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();
    const formData = new FormData();
    formData.append("kind", "text");
    formData.append("text_body", text);

    try {
      await api.post(`/public/${code}/reply/`, formData);
      setSuccess(true);
      setTimeout(() => navigate("/thanks"), 1500);
    } catch (err) {
      console.error(err);
      setError("El mensaje ha expirado o hubo un error.");
    }
  };

  return (
    <Container className="py-5">
      <h3>Responder al mensaje 🕊️</h3>
      {error && <Alert variant="danger">{error}</Alert>}
      {success && <Alert variant="success">¡Respuesta enviada!</Alert>}

      <Form onSubmit={handleSubmit}>
        <Form.Group className="mb-3">
          <Form.Label>Tu mensaje</Form.Label>
          <Form.Control
            as="textarea"
            rows={4}
            value={text}
            onChange={(e) => setText(e.target.value)}
            required
          />
        </Form.Group>
        <Button type="submit" variant="primary">Enviar respuesta</Button>
      </Form>
    </Container>
  );
}
