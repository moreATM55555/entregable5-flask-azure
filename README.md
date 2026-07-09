# Entregable 5 — API Flask con MySQL, Docker y despliegue en Azure

API backend en Flask conectada a una base de datos MySQL, contenerizada con Docker
y Docker Compose, publicada en Azure Container Registry y desplegada en Azure
Container Apps con un pipeline CI/CD de GitHub Actions.

## Endpoints

| Método | Ruta      | Descripción                                  |
| ------ | --------- | -------------------------------------------- |
| GET    | `/`       | Comprobación básica de que la API responde   |
| GET    | `/health` | Verifica la conexión con la base de datos    |
| GET    | `/items`  | Lista los items almacenados                  |
| POST   | `/items`  | Crea un item (`nombre` obligatorio)          |

## Variables de entorno

Ver `.env.example`. El fichero `.env` real no se sube al repositorio.

## Ejecución en local

```bash
docker-compose up --build
```

La API queda disponible en `http://localhost:5000`.
