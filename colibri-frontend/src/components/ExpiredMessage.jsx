import React from "react";
import { Container, Alert } from "react-bootstrap";

export default function ExpiredMessage() {
  return (
    <Container className="py-5 text-center">
      <Alert variant="warning">
        <h4>⏳ El mensaje ha expirado</h4>
        <p>Este mensaje ya no está disponible.</p>
      </Alert>
    </Container>
  );
}
