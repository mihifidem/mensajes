import React from "react";
import { Container, Row, Col, Button } from "react-bootstrap";

export default function Home() {
  return (
    <Container className="text-center py-5">
      <Row>
        <Col>
          <h1 className="mb-4">🕊️ Bienvenido a Colibrí</h1>
          <p>Escanea el código QR o etiqueta NFC para ver el mensaje que te enviaron.</p>
          <Button variant="primary" href="/c/NFCQ-TEST01">
            Simular lectura de código
          </Button>
        </Col>
      </Row>
    </Container>
  );
}
