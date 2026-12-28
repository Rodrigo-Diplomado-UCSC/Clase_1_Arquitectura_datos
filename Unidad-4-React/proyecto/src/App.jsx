import React, { useState } from "react";
import "./estilos.css";
import { LIBROS } from "./datos.js";

// =====================================================================
// LANDING · LIBRERÍA ALEPH — mini curso de React (100 % front)
// =====================================================================
// Hay 4 TODOs (Ctrl+F: T1, T2, T3 y T4). T1 y T2 mueven estado;
// T3 y T4 crean componentes propios. Cada uno tiene su lección.
// La teoría está en ..\Curso_React.md y los datos viven en datos.js:
// un array simple, sin servidor ni promesas.
// =====================================================================

// Iconos de Bootstrap Icons (licencia MIT). Busca más en icones.js.org:
// copia el <path d="…"> del icono que quieras y pégalo en este mapa.
// `fr: 1` indica que el SVG usa fill-rule="evenodd" (lo dice el snippet
// de iconify); si el icono lo trae, ponlo, si no, omite la bandera.
const ICONOS = {
  libro: { d: ["M1 2.828c.885-.37 2.154-.769 3.388-.893c1.33-.134 2.458.063 3.112.752v9.746c-.935-.53-2.12-.603-3.213-.493c-1.18.12-2.37.461-3.287.811zm7.5-.141c.654-.689 1.782-.886 3.112-.752c1.234.124 2.503.523 3.388.893v9.923c-.918-.35-2.107-.692-3.287-.81c-1.094-.111-2.278-.039-3.213.492zM8 1.783C7.015.936 5.587.81 4.287.94c-1.514.153-3.042.672-3.994 1.105A.5.5 0 0 0 0 2.5v11a.5.5 0 0 0 .707.455c.882-.4 2.303-.881 3.68-1.02c1.409-.142 2.59.087 3.223.877a.5.5 0 0 0 .78 0c.633-.79 1.814-1.019 3.222-.877c1.378.139 2.8.62 3.681 1.02A.5.5 0 0 0 16 13.5v-11a.5.5 0 0 0-.293-.455c-.952-.433-2.48-.952-3.994-1.105C10.413.809 8.985.936 8 1.783"] },
};

// Un componente también sabe dibujar cosas: recibe el nombre del icono
// y su tamaño (props), y devuelve un <svg>. Lección 1 en acción.
function Icono({ nombre, tamano = 18 }) {
  const icono = ICONOS[nombre];
  return (
    <svg viewBox="0 0 16 16" width={tamano} height={tamano} aria-hidden="true">
      {icono.d.map((d, i) => (
        <path key={i} d={d} fill="currentColor"
          fillRule={icono.fr ? "evenodd" : undefined} />
      ))}
    </svg>
  );
}

/* ------------------------- Lección 1 · componentes y listas (resuelto) */

// El encabezado recibe props y se dibuja a sí mismo; la bolsa llega
// como prop y aparece en la esquina derecha.
function Encabezado({ titulo, subtitulo, bolsa }) {
  return (
    <header className="encabezado">
      <span className="marca"><Icono nombre="libro" tamano={22} /></span>
      <div>
        <h1>{titulo}</h1>
        <p>{subtitulo}</p>
      </div>
      <nav className="nav">
        <a href="#catalogo">Catálogo</a>
        <a href="#pie">Contacto</a>
      </nav>
      <span className="bolsa-chip">🛍️ Bolsa: {bolsa}</span>
    </header>
  );
}

// Un libro = una tarjeta. El botón "Añadir" no sabe nada de la bolsa:
// solo llama a la prop onAñadir que recibió de App (lecciones 1 y 3).
function TarjetaLibro({ libro, onAñadir }) {
  return (
    <article className="tarjeta" data-cat={libro.categoria}>
      <div className="portada">
        {libro.tag && <span className="portada-tag">{libro.tag}</span>}
        <span className="portada-titulo">{libro.titulo}</span>
        <span className="portada-autor">{libro.autor}</span>
      </div>
      <div className="tarjeta-cuerpo">
        <span className="tarjeta-categoria">{libro.categoria}</span>
        <h3>{libro.titulo}</h3>
        <p className="tarjeta-autor">{libro.autor}</p>
        <div className="tarjeta-fila">
          <span className="tarjeta-precio">${libro.precio.toLocaleString("es-CL")}</span>
          <button className="boton" onClick={onAñadir}>Añadir</button>
        </div>
      </div>
    </article>
  );
}

/* ------------ T3 (Lección 4) · tu primer componente propio -------------
   La franja de números repite el mismo <div> tres veces. Créalo tú, aquí
   arriba, y reemplaza los 3 <div> de la franja stats:

   function Dato({ numero, texto }) {
     return (
       <div>
         <strong>{numero}</strong>
         <span>{texto}</span>
       </div>
     );
   }

   <Dato numero="2" texto="tiendas: centro y parque" />
   <Dato numero="+4.000" texto="títulos seleccionados" />
   <Dato numero="2 h" texto="retiro gratis en tienda" />

   Verificación: la franja se ve igual que antes, sin JSX repetido. */

/* ------------------------------------------------------------------ App */

export default function App() {
  // La bolsa ya tiene su estado (lección 3): arranca en 0 y setBolsa es
  // la única forma de cambiarlo. En T2 solo falta conectarla.
  const [bolsa, setBolsa] = useState(0);
  const [promoVisible, setPromoVisible] = useState(false);

  // T1 (Lección 2) · Crea tu primer estado y haz funcionar el botón del
  // héroe:
  //   1. Crea el estado:  const [promoVisible, setPromoVisible] = useState(false);
  //   2. En el botón de abajo:  onClick={() => setPromoVisible(!promoVisible)}
  //   3. Justo después del botón, agrega el banner condicional:
  //        {promoVisible && (
  //          <p className="promo">−10 % con el código ALEPH10</p>
  //        )}
  // Verificación: al hacer clic, el banner aparece y desaparece.

  return (
    <div className="landing">
      <Encabezado
        titulo="Librería Aleph"
        subtitulo="Novela, poesía e infantil · tiendas centro y parque"
        bolsa={bolsa}
      />

      {/* -------- T1 (Lección 2) · el botón de la promoción --------
          onClick todavía está vacío: resuélvelo siguiendo el comentario
          de arriba. El banner no se dibuja hasta que promoVisible sea
          true (lo agregas tú en el paso 3). */}
      <section className="heroe">
        <p className="hero-eyebrow">Librería independiente · desde 2016</p>
        <h2>Libros para estas noches largas</h2>
        <p className="hero-bajada">Retiro gratis en las dos tiendas y el café
          de la casa por cuenta de la librería, esta semana.</p>
        <button
          className="boton principal"
          onClick={() => {}setPromoVisible(!promoVisible)}
        >
          Ver la promoción de la semana
        </button>
        {promoVisible && (<p className="promo">−10 % con el código ALEPH10</p>)}
        <p><a className="hero-link" href="#catalogo">Ver el catálogo ↓</a></p>
      </section>

      {/* T3 (Lección 4) · crea el componente Dato (arriba) y reemplaza
          estos 3 <div> por <Dato numero=… texto=… /> */}
      <section className="stats" aria-label="La librería en números">
        <div><strong>2</strong><span>tiendas: centro y parque</span></div>
        <div><strong>+4.000</strong><span>títulos seleccionados</span></div>
        <div><strong>2 h</strong><span>retiro gratis en tienda</span></div>
      </section>

      {/* -------- T2 (Lección 3) · la bolsa --------
          El catálogo ya se dibuja con map desde datos.js y cada tarjeta
          recibe su onAñadir. Falta una sola palabra por línea: el
          onAñadir debe llamar a setBolsa(bolsa + 1). */}
      <section className="catalogo" id="catalogo" aria-label="Catálogo">
        <div className="catalogo-cab">
          <h3>Catálogo de la semana</h3>
          <p>Seleccionado por nuestro equipo todos los lunes.</p>
        </div>
        {/* T4 (Lección 5) · crea el Buscador (arriba, junto a Dato) y
            dibújalo aquí:  <Buscador onCambiar={setBusqueda} />
            El estado nace en App:  const [busqueda, setBusqueda] =
            useState("")  y la rejilla se filtra con
            LIBROS.filter((l) => l.titulo.toLowerCase()
              .includes(busqueda.toLowerCase())).map(…)
            Verificación: al escribir «dragón» queda un solo libro. */}
        <div className="rejilla">
          {LIBROS.map((libro) => (
            <TarjetaLibro
              key={libro.titulo}
              libro={libro}
              onAñadir={() => {}}
            />
          ))}
        </div>
      </section>

      <footer className="pie" id="pie">
        <p className="pie-marca">Librería Aleph</p>
        <p>Av. Providencia 1234 · Ignacio Carrera Pinto 56 · hola@libreriaaleph.cl</p>
        <p className="pie-nota">Mini curso de React: cuando esto funcione, el
          tablero final (Mercado Sur) te va a resultar conocido 😉</p>
      </footer>
    </div>
  );
}