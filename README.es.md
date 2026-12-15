<div align="center">

<img src="docs/banner.png" alt="Job Hunter: una skill de Claude que lleva tu búsqueda de empleo" width="100%">

# Job Hunter

**Una skill de Claude que lleva toda tu búsqueda de empleo (CV, perfiles, ofertas, candidaturas y entrevistas) desde tu propio Chrome.**

[![Licencia: MIT](https://img.shields.io/badge/licencia-MIT-c2410c.svg)](LICENSE)
[![Claude Skill](https://img.shields.io/badge/Claude-Skill-d97757.svg)](https://docs.claude.com)
[![Python 3.8+](https://img.shields.io/badge/python-3.8%2B-3776ab.svg)](#requisitos)
[![Idiomas](https://img.shields.io/badge/CV-ES%20%7C%20EN-555.svg)](#diseños-de-cv)
[![PRs bienvenidas](https://img.shields.io/badge/PRs-bienvenidas-22c55e.svg)](#contribuir)

[English](README.md) · **Español**

[Empezar](#empezar) · [Cómo funciona](#cómo-funciona) · [Qué obtienes](#qué-obtienes) · [Scripts](#los-scripts) · [Preguntas](#preguntas-frecuentes)

</div>

---

## Por qué

Buscar trabajo son los mismos 40 minutos una y otra vez: adaptar el CV a esta oferta, arreglar el perfil, leer requisitos, rellenar el mismo formulario, pegar las mismas respuestas y olvidar dónde te has inscrito.

**Job Hunter lo convierte en una conversación.** Le dices *"búscame trabajo, este es mi CV"*. Claude te hace unas preguntas una sola vez, rehace tu CV, arregla tu LinkedIn, InfoJobs y GitHub, puntúa cada oferta contra tu perfil real y se inscribe **solo en las que apruebas**, desde tu navegador y con tus sesiones. Cuando una empresa contesta, te prepara la entrevista.

Nació durante una búsqueda de empleo real en España, y cada regla que tiene viene de algo que salió mal de verdad.

## Empezar

**1. Instala la skill**

| Dónde | Cómo |
|---|---|
| **App de Claude** (claude.ai / escritorio) | Descarga [`job-hunter.skill`](job-hunter.skill) y añádela en *Configuración → Capacidades → Skills*. |
| **Claude Code** | `git clone https://github.com/HugoCatl/job-hunter-skill && cp -r job-hunter-skill/job-hunter ~/.claude/skills/` |

**2. Conecta Claude in Chrome** y deja Chrome abierto con tus sesiones de LinkedIn, InfoJobs y GitHub. *(Sin él también tienes los CV, las puntuaciones, los mensajes y la preparación de entrevistas.)*

**3. Díselo:**

> *"Búscame trabajo, este es mi CV"*

¿Solo quieres una parte? Pídela directamente:

> *"¿Encajo en esta oferta?"* · *"Arréglame el GitHub"* · *"Hazme el CV en inglés"* · *"Prepárame la entrevista con Acme del jueves"*

## Cómo funciona

```mermaid
flowchart LR
    A["📄 Tu CV<br/>+ 4 preguntas"] --> B["🎨 CV<br/>3 diseños · ES/EN · Word"]
    B --> C["🔧 Perfiles<br/>LinkedIn · InfoJobs<br/>Tecnoempleo · GitHub"]
    C --> D["🔎 Búsqueda<br/>+ puntuación"]
    D --> E{"✅ Apruebas<br/>la lista"}
    E --> F["📨 Candidaturas<br/>CV adaptado a cada oferta"]
    F --> G["📊 Informe<br/>+ registro"]
    G --> H["🎤 Entrevistas<br/>+ simulacro"]
    G -.-> I["🔁 Seguimiento y<br/>búsquedas programadas"]
```

| # | Fase | Qué pasa |
|---|---|---|
| 1 | **Datos** | Lee tu CV (y saca tu foto de él) y te pregunta una sola vez qué ha cambiado, qué puestos buscas, la zona, el salario, el inglés y la disponibilidad. Lo guarda todo en `profile.json`. |
| 2 | **CV** | 3 diseños de una página para elegir, en español o inglés, con enlaces que se pueden pulsar, y versión Word si algún portal la pide. Te redacta el mensaje corto para las candidaturas. |
| 3 | **Perfiles** | Actualiza LinkedIn (experiencia, proyectos, aptitudes destacadas), InfoJobs (experiencia, estudios, habilidades, preferencias, CV adjunto), los portales tech españoles y GitHub (repos fijados, README de perfil, descripciones). Relee letra a letra cada texto que guarda. |
| 4 | **Búsqueda** | Busca en LinkedIn, InfoJobs, Tecnoempleo, Manfred, Welcome to the Jungle, Indeed… y da a cada oferta una **puntuación de encaje**. Se salta aquellas en las que ya te has inscrito. |
| 5 | **Lista corta** | Te enseña las ofertas con su nota, por qué encajan y los riesgos. **No envía nada hasta que las marcas.** |
| 6 | **Candidaturas** | Un CV adaptado a cada oferta (con nombre neutro), respuestas honestas a las preguntas, confirmación comprobada y todo apuntado en el registro. |
| 7 | **Informe** | Qué se ha enviado, qué se ha descartado y por qué, y qué debes revisar *tú*. |
| 8 | **Entrevistas** | Investiga la empresa y te prepara el pitch de 60 segundos, 3 historias STAR con tu experiencia real, las preguntas probables, respuestas honestas para lo que no sabes y preguntas para ellos. Y hace un simulacro contigo. |
| 9 | **Mantenimiento** | Seguimiento de las ofertas sin respuesta y, si quieres, una búsqueda programada dos veces por semana. |

## Qué obtienes

### Diseños de CV

| Clásico | Moderno | Editorial |
|---|---|---|
| ![classic](docs/preview_classic.png) | ![modern](docs/preview_modern.png) | ![editorial](docs/preview_editorial.png) |

Una página A4, foto opcional y enlaces que se pueden pulsar en el PDF. Cada texto puede ser bilingüe (`{"es": …, "en": …}`), así que con un solo perfil tienes los dos idiomas. ¿Te piden Word? `build_docx.py` genera el `.docx` (y el PDF).

### Puntuación de encaje para cada oferta

```text
$ python3 scripts/fit_score.py profile.json ofertas/acme_ia-junior.txt

Encaje: 82/100 · ✅ Encaja

Imprescindibles:
  - Tienes: Git, LLMs, Python, SQL
Valorables:
  - Tienes: AI agents, REST APIs, React
  - Lo tienes pero el CV no lo destaca → súbelo en el CV adaptado: Docker
  - No lo tienes → responde con honestidad, no lo añadas al CV: FastAPI, LangChain
Requisitos duros:
  - Experiencia pedida: 1 · tú: 1
  - Inglés: B2
```

Reconoce unas 150 tecnologías con sus variantes en español e inglés. Separa lo imprescindible de lo valorable usando los propios apartados de la oferta, y revisa años de experiencia, titulación, nivel de inglés y carnet de conducir. El código de salida `0/1/2` significa encaja / al límite / descartar.

### Un mensaje que suena a persona

```text
$ python3 scripts/app_message.py profile.json --company "Acme Vision" \
    --role "Desarrollador IA Junior" --why "aplicáis IA al control de calidad industrial" --referral

Hola,

Soy Alex (Desarrollador · IA aplicada, Python y React) y he visto la oferta de Desarrollador IA
Junior en Acme Vision: encaja mucho con lo que hago. En mi último puesto, en Empresa Ejemplo S.L.:
desarrollo desde cero de una plataforma interna con IA para analizar datos; …

Me atrae especialmente que aplicáis IA al control de calidad industrial. Conozco a una persona que
trabaja ahí, y me ha hablado muy bien del equipo. Algunos de mis proyectos públicos están en
github.com/alex. Incorporación inmediata. Me gustaría tener una entrevista para que podamos
conocernos mejor.
```

Es un borrador hecho solo con datos de tu perfil, que Claude reescribe luego con tu tono. `--referral` menciona a un conocido **sin dar su nombre**. `--followup` escribe el "¿hay novedades?" a los diez días.

### Un registro fiable

```text
$ python3 scripts/tracker.py summary
**8 candidaturas** · 3 descartadas

| # | Plataforma | Empresa | Puesto           | Lugar    | CV                  | Estado    |
|---|------------|---------|------------------|----------|---------------------|-----------|
| 1 | LinkedIn   | Acme    | Desarrollador IA | Valencia | Alex_CV_IA.pdf      | interview |
| 2 | InfoJobs   | Globex  | Full Stack Jr    | Remoto   | Alex_CV_FullStack…  | applied   |
…
$ python3 scripts/tracker.py followup --days 10
```

Detecta duplicados (nunca te inscribes dos veces), guarda el estado de cada candidatura, desde `shortlisted` hasta `offer`, y te da la lista de seguimientos pendientes.

## Reglas que siempre cumple

| | |
|---|---|
| 🧾 **No inventa nada** | Ni experiencia, ni cifras, ni títulos, ni habilidades. A las preguntas de los formularios contesta con honestidad ("0 años", "No"). Lo que te falta va a la preparación de la entrevista, nunca al CV. |
| 🔑 **Las contraseñas las pones tú** | Claude nunca inicia sesión por ti, nunca envía una contraseña guardada y no crea cuentas sin preguntar. |
| ✅ **Primero apruebas tú** | No envía ninguna candidatura antes de que marques la lista. Los cambios públicos (GitHub, publicaciones) te los enseña antes de hacerlos. |
| 🍪 **Privacidad por defecto** | Rechaza las cookies y no escribe a reclutadores salvo que se lo pidas. Anonimiza los clientes que quieras ocultar. |
| 🏷️ **Nombres de archivo neutros** | Los portales guardan todos los CV que subes, así que se llaman `Nombre_CV_IA.pdf` y nunca llevan el nombre de otra empresa. |
| 🔍 **Lo comprueba todo** | Relee lo que ha escrito (al teclear se pueden perder letras) y comprueba la confirmación de cada candidatura. |

## Plataformas

| Plataforma | Perfil | Búsqueda | Candidatura | Notas |
|---|:-:|:-:|:-:|---|
| **LinkedIn** | ✅ | ✅ | ✅ Solicitud sencilla | Experiencia, proyectos, aptitudes, Acerca de, 5 aptitudes destacadas |
| **InfoJobs** | ✅ | ✅ | ✅ | Experiencia, estudios, habilidades, preferencias, CV adjunto |
| **Tecnoempleo** | ✅ | ✅ | ✅ | Tecnologías con años, como filtran los reclutadores |
| **Ticjob** | ✅ | ✅ | ✅ | |
| **Manfred** | ✅ | ✅ | interés | Todas las ofertas muestran empresa y salario |
| **Welcome to the Jungle** | ✅ | ✅ | ✅ | Startups, equipos en inglés |
| **Indeed** | — | ✅ | ✅ | Suele redirigir a la web de la empresa |
| **Webs de empresa** (Workday, Greenhouse, Lever…) | — | — | ✅ | Pregunta antes de crear una cuenta |
| **GitHub** | ✅ | — | — | Repos fijados, README de perfil, descripciones |

## Los scripts

Todo lo que ejecuta Claude es código sencillo y legible, y también puedes usarlo a mano.

| Script | Qué hace |
|---|---|
| [`build_cv.py`](job-hunter/scripts/build_cv.py) | `profile.json` → CV de una página (HTML + PDF) en `classic` / `modern` / `editorial`, `--lang es\|en` |
| [`build_docx.py`](job-hunter/scripts/build_docx.py) | `profile.json` → CV en Word con enlaces reales y foto, `--pdf` con LibreOffice |
| [`fit_score.py`](job-hunter/scripts/fit_score.py) | Oferta + perfil → nota, veredicto, coincidencias, puntos fuertes ocultos, huecos, requisitos duros |
| [`app_message.py`](job-hunter/scripts/app_message.py) | Mensaje de candidatura para LinkedIn, email o carta de presentación, y `--followup` |
| [`tracker.py`](job-hunter/scripts/tracker.py) | `applications.csv`: `add`, `check`, `update`, `list`, `followup`, `summary` |
| [`github_readme.py`](job-hunter/scripts/github_readme.py) | `profile.json` → README de tu perfil de GitHub |
| [`extract_photo.py`](job-hunter/scripts/extract_photo.py) | Saca la foto (con transparencia) de tu CV antiguo en PDF |
| [`browser/*.js`](job-hunter/scripts/browser) | Fragmentos para Claude in Chrome: subir archivos sin la ventana del sistema, rellenar textos largos sin perder letras, verificar lo guardado, leer requisitos, avanzar la Solicitud sencilla de LinkedIn y ayudas para InfoJobs |

La estructura completa del repo está en el [README en inglés](README.md#the-scripts).

## Requisitos

| Para | Necesitas |
|---|---|
| Todo | Claude con Skills activadas (app o Claude Code) |
| La parte web (perfiles, candidaturas) | **Claude in Chrome** conectado, con Chrome abierto y tus sesiones iniciadas |
| CV en PDF | Python 3.8+ y Google Chrome / Chromium |
| CV en Word | `pip install python-docx` (+ LibreOffice para `--pdf`) |
| Sacar la foto | `poppler-utils` (`pdfimages`) y Pillow |

## Preguntas frecuentes

<details>
<summary><b>¿Se inscribe sola en cualquier oferta?</b></summary>

No. Busca y puntúa, te enseña una lista corta y espera. Solo se inscribe en las que marcas, y apunta cada una. Las búsquedas programadas también se paran en la lista.
</details>

<details>
<summary><b>¿Miente en mi CV para pasar filtros?</b></summary>

No: es la primera regla. La puntuación separa *"lo tienes pero el CV no lo destaca"* (se sube en el CV adaptado) de *"no lo tienes"* (se responde con honestidad y se prepara para la entrevista, pero nunca se añade).
</details>

<details>
<summary><b>¿Claude ve mis contraseñas?</b></summary>

No. Trabaja en tu Chrome, donde ya tienes las sesiones iniciadas. Si una web te pide entrar, se para y te pide que lo hagas tú.
</details>

<details>
<summary><b>No estoy en España / no soy desarrollador.</b></summary>

El flujo, el generador de CV, el registro, los mensajes y la preparación de entrevistas sirven para cualquiera. Las guías de portales están más afinadas para España y perfiles tech, y la receta genérica cubre la mayoría de webs de empleo de empresas. Las PR con guías de otros países son muy bienvenidas.
</details>

<details>
<summary><b>¿Está permitido automatizar candidaturas?</b></summary>

Las condiciones de los portales pueden limitar la automatización. La skill va a ritmo humano, usa tu propio navegador con tu sesión iniciada y solo se inscribe en las ofertas que apruebas. Tú sigues siendo responsable de lo que se envía.
</details>

## Próximos pasos

- [ ] Guías para más países (Reino Unido, Alemania, portales de Latinoamérica)
- [ ] Importar el perfil desde la exportación de datos de LinkedIn
- [ ] Más diseños de CV
- [ ] Afinar `fit_score.py` con más ofertas reales

## Contribuir

Las issues y PR son bienvenidas, sobre todo guías de portales (las webs cambian a menudo) y diseños de CV nuevos. Respeta las reglas: no inventar nada, el usuario aprueba y el usuario pone las contraseñas.

## Licencia

[MIT](LICENSE) © Hugo Catalán · Las guías de portales describen lo que funcionaba en diciembre de 2026.
