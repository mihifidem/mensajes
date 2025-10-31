import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { Container, Spinner, Card, Button } from "react-bootstrap";
import api from "../api/api";

export default function MessageViewer() {
  const { code } = useParams();
  const navigate = useNavigate();
  const [thread, setThread] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get(`/public/${code}/`)
      .then(res => {
        setThread(res.data);
        setLoading(false);
      })
      .catch(err => {
        if (err.response && err.response.status === 410) {
          navigate("/expired");
        } else {
          console.error(err);
        }
      });
  }, [code, navigate]);

  if (loading) {
    return (
      <Container className="text-center py-5">
        <Spinner animation="border" />
        <p className="mt-3">Cargando mensaje...</p>
      </Container>
    );
  }

  return (
    <Container className="py-5">
      <Card className="shadow-sm p-4">
        <h3 className="mb-4">Mensaje recibido 💌</h3>

        {thread.messages.map(msg => (
          <div key={msg.id} className="mb-4">
            {msg.kind === "text" && <p>{msg.text_body}</p>}
            {msg.kind === "video" && (
              <video controls width="100%">
                <source src={msg.media_file} type="video/mp4" />
              </video>
            )}
            {msg.kind === "audio" && (
              <audio controls>
                <source src={msg.media_file} type="audio/mp3" />
              </audio>
            )}
          </div>
        ))}

        <Button variant="success" href={`/reply/${code}`}>
          Responder mensaje 💬
        </Button>
      </Card>
    </Container>
  );
}
