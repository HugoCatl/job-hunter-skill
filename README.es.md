# 🎯 Job Hunter: una skill de Claude que lleva tu búsqueda de empleo

Español · **[English](README.md)**

Le das tu CV a Claude y él se encarga del resto, **desde tu propio Chrome**:

1. **Te pregunta** qué ha cambiado, qué puestos buscas, la zona, el salario, tu nivel de inglés y tu disponibilidad.
2. **Rehace tu CV** en 3 diseños para que elijas uno y prepara **una versión adaptada a cada oferta**, en español o en inglés.
3. **Actualiza tus perfiles**:
   - **LinkedIn:** experiencia, proyectos y aptitudes destacadas.
   - **InfoJobs:** experiencia, estudios, habilidades, preferencias y CV adjunto.
   - **Portales tech españoles:** Tecnoempleo, Manfred, Ticjob…
   - **GitHub:** repos fijados, README de perfil y descripciones de los proyectos.
4. **Busca ofertas**, les da una **puntuación de encaje** con tu perfil y te enseña una **lista corta** (✅ encaja · ⚠️ al límite · ❌ descartada).
5. **Envía las candidaturas** que apruebes (Solicitud sencilla de LinkedIn, InfoJobs y otros portales) y **apunta cada una en un registro**.
6. Te da un **informe** con lo que se ha enviado, lo que se ha descartado y por qué, y lo que conviene que revises.
7. **Te prepara las entrevistas:** investiga la empresa, te escribe el pitch y tus historias STAR con tu experiencia real, las preguntas probables, cómo responder con honestidad a lo que no sabes, y hace un simulacro contigo.

| Clásico | Moderno | Editorial |
|---|---|---|
| ![classic](docs/preview_classic.png) | ![modern](docs/preview_modern.png) | ![editorial](docs/preview_editorial.png) |

## Reglas que siempre cumple

- **No inventa nada:** ni experiencia, ni cifras, ni habilidades. Contesta con honestidad a las preguntas de los formularios.
- **Las contraseñas y los códigos los pones tú.** Nunca inicia sesión por ti.
- **No envía nada hasta que apruebas la lista.**
- Rechaza siempre las cookies y no escribe a reclutadores salvo que se lo pidas.
- Los CV se suben con **nombres neutros**, para que ninguna empresa vea el nombre de otra.

## Instalación

**App de Claude (claude.ai / escritorio):**

1. Descarga la carpeta `job-hunter` en zip (o el archivo `.skill` de una release).
2. Añádela en *Configuración → Capacidades → Skills*.
3. Para la parte del navegador necesitas también **Claude in Chrome**.

**Claude Code:**

```bash
git clone https://github.com/HugoCatl/job-hunter-skill.git
cp -r job-hunter-skill/job-hunter ~/.claude/skills/
```

Después solo tienes que decir: *"Búscame trabajo, este es mi CV"*.

## Uso manual de los scripts

**Generar el CV en los 3 diseños:**

```bash
python3 job-hunter/scripts/build_cv.py job-hunter/templates/profile.example.json --style all --lang es --out out/
```

Necesitas Python 3.8 o superior y Google Chrome/Chromium para el PDF. Cada campo de texto puede ser un texto normal o `{"es": "...", "en": "..."}`. Para poner negrita usa `<b>…</b>`.

**Puntuar una oferta contra tu perfil:**

```bash
python3 job-hunter/scripts/fit_score.py job-hunter/templates/profile.example.json oferta.txt
```

Devuelve una nota de 0 a 100, lo que tienes, lo que tienes pero el CV no destaca y lo que te falta (eso nunca se añade al CV).

**Generar el README de tu perfil de GitHub:**

```bash
python3 job-hunter/scripts/github_readme.py job-hunter/templates/profile.example.json --out README.md
```

**Registrar y consultar candidaturas:**

```bash
python3 job-hunter/scripts/tracker.py add --platform InfoJobs --company Acme --title "Programador junior" --cv Alex_CV_IA.pdf
python3 job-hunter/scripts/tracker.py summary
```

En el [README en inglés](README.md#whats-inside) tienes el detalle de cada archivo.

## Aviso

Los portales pueden limitar en sus condiciones de uso el envío automatizado de candidaturas. La skill va a ritmo humano, usa tu propio navegador con tu sesión iniciada y solo se inscribe en las ofertas que apruebas. Tú sigues siendo responsable de lo que se envía. Las webs de los portales cambian a menudo; las guías describen lo que funcionaba en diciembre de 2026.

## Licencia

MIT © Hugo Catalán
