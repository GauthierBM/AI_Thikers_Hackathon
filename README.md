# Svelte + Django Docker Application

A modern web application with Svelte frontend and Django backend, containerized with Docker and orchestrated with Docker Compose.

## Architecture

- **Frontend**: Svelte with dual build systems - Vite (Port 5173) + Webpack (Port 5174)
- **Templating**: Pug templates supported in both build systems
- **Styling**: Tailwind CSS + Sass/SCSS with PostCSS processing
- **Backend**: Django with Django REST Framework (Port 8000)
- **Database**: PostgreSQL (Port 5432)
- **Containerization**: Docker + Docker Compose

## Build Systems

The project supports two frontend build systems running simultaneously:

### Vite (Default - Port 5173)
- **Development**: `npm run dev`
- **Production**: `npm run build`
- **Features**: Fast development server, optimized builds, SvelteKit integration
- **Pug Support**: Enabled via svelte-preprocess
- **Tailwind + Sass**: Full PostCSS pipeline with auto-processing

### Webpack (Alternative - Port 5174)
- **Development**: `npm run webpack:dev`
- **Production**: `npm run webpack:build`
- **Features**: Hot module replacement, TypeScript support, CSS bundling
- **Pug Support**: Enabled via pug-loader and svelte-preprocess
- **Tailwind + Sass**: Complete Sass and PostCSS loader chain

## Styling Technologies

### Tailwind CSS
- **Configuration**: `tailwind.config.js` with custom theme
- **Processing**: PostCSS with Autoprefixer
- **Features**: Utility classes, custom components, responsive design
- **Usage**: 
  ```svelte
  <div class="bg-primary-600 text-white px-4 py-2 rounded-lg">
    Styled with Tailwind
  </div>
  ```

### Sass/SCSS
- **Features**: Variables, mixins, nested selectors, functions
- **Imports**: `_variables.scss` with design tokens
- **Processing**: sass-loader with source maps
- **Usage**:
  ```scss
  @import 'variables';
  
  .component {
    background: $primary-color;
    @include respond-to('md') {
      padding: $spacing-lg;
    }
  }
  ```

### Combined Styling
Both systems can be used together:
```svelte
<script>
  import './styles/main.scss'; // Sass styles
</script>

template(lang="pug")
  .container(class="bg-gradient-to-br from-blue-50 to-indigo-100")
    h1.text-4xl.font-bold Styled with Pug + Tailwind + Sass
```

## Templating with Pug

Both build systems support Pug templating in Svelte components:

```svelte
<script>
  let name = 'World';
</script>

template(lang="pug")
  .container
    h1 Hello #{name}!
    p This is rendered with Pug templating.
    
    .features
      h2 Features:
      ul
        li ✅ Pug templates
        li ✅ Svelte reactivity
        li ✅ Tailwind CSS utilities
        li ✅ Sass preprocessing
```

## Access Points

- **Vite Frontend**: http://localhost:5173
- **Webpack Frontend**: http://localhost:5174
- **Backend API**: http://localhost:8000/api/hello/
- **Django Admin**: http://localhost:8000/admin/

## Project Structure

```
hackathon_luma/
├── backend/
│   ├── myproject/
│   │   ├── __init__.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   └── asgi.py
│   ├── manage.py
│   ├── Dockerfile
│   ├── requirements.txt
│   └── .dockerignore
├── frontend/
│   ├── src/
│   │   ├── routes/
│   │   ├── app.html
│   │   ├── app.css
│   │   └── ...
│   ├── package.json
│   ├── vite.config.ts
│   ├── svelte.config.js
│   ├── tsconfig.json
│   ├── Dockerfile
│   └── .dockerignore
├── docker-compose.yml
└── README.md
```

## Prerequisites

- Docker installed on your system
- Docker Compose installed on your system

## Quick Start

1. **Clone or navigate to the project directory:**
   ```bash
   cd hackathon_luma
   ```

2. **Start all services:**
   ```bash
   docker-compose up --build
   ```

3. **Access the application:**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - Backend API Hello: http://localhost:8000/api/hello/
   - Django Admin: http://localhost:8000/admin/

## Development

### Running in Development Mode

```bash
docker-compose up --build
```

This will start:
- Svelte development server with hot reload
- Django development server
- PostgreSQL database

### Making Changes

- **Frontend changes**: Files in `frontend/src/` will auto-reload
- **Backend changes**: Python files will auto-reload
- **Database changes**: You'll need to run migrations manually

### Database Management

Run Django migrations:
```bash
docker-compose exec backend python manage.py migrate
```

Create a superuser for Django admin:
```bash
docker-compose exec backend python manage.py createsuperuser
```

## API Endpoints

### Hello World API
- **URL**: `/api/hello/`
- **Method**: GET
- **Response**: 
  ```json
  {
    "message": "Hello from Django backend!"
  }
  ```

## Environment Variables

The application uses environment variables for configuration. You can create a `.env` file in the project root:

```env
# Django
SECRET_KEY=your-secret-key-here
DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1,backend

# Database
DB_NAME=django_db
DB_USER=django_user
DB_PASSWORD=django_password
DB_HOST=db
DB_PORT=5432
```

## Docker Commands

### Build and start services
```bash
docker-compose up --build
```

### Stop services
```bash
docker-compose down
```

### View logs
```bash
docker-compose logs -f
```

### Access backend container
```bash
docker-compose exec backend bash
```

### Access frontend container
```bash
docker-compose exec frontend sh
```

## Production Deployment

For production deployment, consider:

1. **Security**:
   - Change default passwords and secret keys
   - Use HTTPS
   - Configure proper CORS settings

2. **Performance**:
   - Use production-ready web server (Gunicorn)
   - Configure database properly
   - Set up static file serving

3. **Monitoring**:
   - Add health checks
   - Set up logging
   - Monitor resource usage

## Troubleshooting

### Common Issues

1. **Port conflicts**: Make sure ports 5173, 8000, and 5432 are available
2. **Database connection**: Ensure PostgreSQL container is running before backend
3. **Build failures**: Check Dockerfile and dependencies

### Reset Everything

```bash
docker-compose down -v
docker system prune -f
docker-compose up --build
```

## Technologies Used

- **Frontend**: Svelte, Vite, TypeScript
- **Backend**: Django, Django REST Framework
- **Database**: PostgreSQL
- **Containerization**: Docker, Docker Compose
- **HTTP Client**: Fetch API (built into browser)

## Contributing

1. Make your changes
2. Test locally with `docker-compose up --build`
3. Ensure all services start correctly
4. Submit your changes

## License

This project is open source and available under the MIT License.
