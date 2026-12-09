/*
 * Catálogo de productos Centurión
 * --------------------------------
 * Lee los datos centralizados (assets/data/productos.json y
 * assets/data/complementos.json) y arma, según la página:
 *   - productos.html  → listado por línea/familia, buscador, filtros y fichas (#catalogo)
 *   - index.html      → cantidades por línea ([data-cuenta])
 *   - distribuidores  → soluciones de exhibición ([data-complementos])
 *
 * Solo se publican los registros con estado "activo".
 * Las rutas se resuelven a partir de la ubicación de este archivo, así que
 * funciona igual en la raíz del dominio y en un subdirectorio
 * (por ejemplo /productos-centurion/ en GitHub Pages).
 */
(function () {
  'use strict';

  var script = document.currentScript;
  var BASE = new URL('../../', script ? script.src : location.href); // raíz del sitio
  var WA = '5491163787553';

  // Anclas de la clasificación anterior (8 líneas) → líneas actuales
  var ALIAS = {
    'prod-especias': 'especias', 'prod-hierbas': 'especias', 'prod-condimentos': 'especias',
    'prod-deshidratados': 'especias', 'prod-salsas': 'especias', 'prod-reposteria': 'reposteria',
    'prod-instantaneos': 'instantaneos', 'prod-postres': 'postres'
  };

  function url(rel) { return new URL(rel, BASE).href; }
  function getJSON(rel) {
    return fetch(url(rel), { cache: 'no-cache' }).then(function (r) {
      if (!r.ok) throw new Error(rel + ' ' + r.status);
      return r.json();
    });
  }
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function norm(s) {
    return String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  }
  function track(name, params) { if (typeof window.gtag === 'function') window.gtag('event', name, params || {}); }

  // ------------------------------------------------------------------ datos
  var datosPromise = null;
  function cargarProductos() {
    if (!datosPromise) {
      datosPromise = getJSON('assets/data/productos.json').then(function (d) {
        var productos = d.productos.filter(function (p) { return p.estado === 'activo'; });
        var lineas = d.lineas.map(function (l) {
          var prods = productos.filter(function (p) { return p.linea === l.id; });
          var familias = l.familias.map(function (f) {
            return Object.assign({}, f, { productos: prods.filter(function (p) { return p.familia === f.id; }) });
          }).filter(function (f) { return f.productos.length; });
          return Object.assign({}, l, { familias: familias, total: prods.length });
        });
        var porLinea = {}; lineas.forEach(function (l) { porLinea[l.id] = l; });
        var porSlug = {}; productos.forEach(function (p) { porSlug[p.slug] = p; });
        var formatos = {}; d.formatos.forEach(function (f) { formatos[f.id] = f.nombre; });
        return { raw: d, productos: productos, lineas: lineas, porLinea: porLinea, porSlug: porSlug, formatos: formatos, formatosLista: d.formatos, catalogoPdf: d.catalogo_pdf || {} };
      });
    }
    return datosPromise;
  }

  // API mínima para otras páginas (por ejemplo, la futura sección "Centurión a granel")
  window.Centurion = window.Centurion || {};
  window.Centurion.datos = cargarProductos;
  window.Centurion.presentacionesGranel = function () {
    return cargarProductos().then(function (D) {
      return D.productos.map(function (p) {
        return Object.assign({}, p, { presentaciones: p.presentaciones.filter(function (x) { return x.granel; }) });
      }).filter(function (p) { return p.presentaciones.length; });
    });
  };

  // --------------------------------------------------------------- helpers UI
  var ICONO_ENVASE = '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M14 8h20l-2 5H16z"/><path d="M12 13h24l2 27a2 2 0 0 1-2 2H12a2 2 0 0 1-2-2z"/><path d="M17 24h14M19 30h10"/></svg>';

  function imagenHTML(p, clase) {
    if (p.imagen) {
      return '<img class="' + clase + '" src="' + esc(url(p.imagen)) + '" alt="' + esc(p.nombre) + ' Centurión" loading="lazy">';
    }
    return '<div class="' + clase + ' ph" role="img" aria-label="Fotografía de ' + esc(p.nombre) + ' en preparación">' +
      ICONO_ENVASE + '<span>Foto en preparación</span></div>';
  }

  function formatosDe(p) {
    var vistos = [];
    p.presentaciones.forEach(function (x) { if (vistos.indexOf(x.formato) < 0) vistos.push(x.formato); });
    return vistos;
  }

  // ===================================================== página de productos
  function initProductos(root) {
    var $ = function (sel) { return root.querySelector(sel); };
    var navLineas = $('[data-lineas]'), navFamilias = $('[data-familias]'), navFormatos = $('[data-formatos]');
    var inputQ = $('[data-buscar]'), out = $('[data-resultados]'), conteo = $('[data-conteo]');
    var dlg = document.getElementById('ficha');
    var estado = { linea: null, familia: null, q: '', formatos: [] };
    var D;

    cargarProductos().then(function (datos) {
      D = datos;
      root.classList.add('listo');
      pintarLineas(); pintarFormatos(); leerHash(true);
      var pdf = D.catalogoPdf && D.catalogoPdf.general;
      document.querySelectorAll('[data-catalogo-pdf]').forEach(function (a) {
        if (pdf) { a.href = url(pdf); a.hidden = false; }
      });
    }).catch(function (e) {
      console.error('Catálogo de productos:', e);
      out.innerHTML = '<p class="cat-vacio">No pudimos cargar el listado de productos. Escribinos por WhatsApp y te enviamos el catálogo.</p>';
    });

    function pintarLineas() {
      navLineas.innerHTML = D.lineas.map(function (l, i) {
        return '<button type="button" class="lin-tile" data-linea="' + l.id + '" style="--lc:' + l.color + '" aria-pressed="false">' +
          '<span class="lin-num">0' + (i + 1) + '</span>' +
          '<span class="lin-name">' + esc(l.nombre) + '</span>' +
          '<span class="lin-concepto">' + esc(l.concepto) + '</span>' +
          '<span class="lin-count">' + l.total + ' productos</span></button>';
      }).join('');
      navLineas.addEventListener('click', function (e) {
        var b = e.target.closest('[data-linea]'); if (!b) return;
        var id = b.dataset.linea;
        setLinea(estado.linea === id ? null : id, true);
      });
    }

    function pintarFamilias() {
      var l = estado.linea && D.porLinea[estado.linea];
      if (!l) { navFamilias.hidden = true; navFamilias.innerHTML = ''; return; }
      navFamilias.hidden = false;
      navFamilias.style.setProperty('--lc', l.color);
      navFamilias.innerHTML = '<button type="button" class="chip' + (estado.familia ? '' : ' on') + '" data-familia="">Todas las familias</button>' +
        l.familias.map(function (f) {
          return '<button type="button" class="chip' + (estado.familia === f.id ? ' on' : '') + '" data-familia="' + f.id + '">' + esc(f.nombre) + ' <small>' + f.productos.length + '</small></button>';
        }).join('');
    }
    navFamilias.addEventListener('click', function (e) {
      var b = e.target.closest('[data-familia]'); if (!b) return;
      estado.familia = b.dataset.familia || null; pintarFamilias(); pintar();
    });

    function pintarFormatos() {
      var usados = {};
      D.productos.forEach(function (p) { formatosDe(p).forEach(function (f) { usados[f] = 1; }); });
      navFormatos.innerHTML = D.formatosLista.filter(function (f) { return usados[f.id]; }).map(function (f) {
        return '<button type="button" class="chip" data-formato="' + f.id + '" aria-pressed="false">' + esc(f.nombre) + '</button>';
      }).join('');
      navFormatos.addEventListener('click', function (e) {
        var b = e.target.closest('[data-formato]'); if (!b) return;
        var id = b.dataset.formato, i = estado.formatos.indexOf(id);
        if (i < 0) estado.formatos.push(id); else estado.formatos.splice(i, 1);
        b.classList.toggle('on', i < 0); b.setAttribute('aria-pressed', i < 0);
        pintar();
      });
    }

    var tq;
    inputQ.addEventListener('input', function () {
      clearTimeout(tq);
      tq = setTimeout(function () {
        estado.q = inputQ.value.trim(); pintar();
        if (estado.q.length > 2) track('buscar_producto', { search_term: estado.q });
      }, 160);
    });

    function setLinea(id, push) {
      estado.linea = id; estado.familia = null;
      navLineas.querySelectorAll('[data-linea]').forEach(function (b) {
        var on = b.dataset.linea === id; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on);
      });
      root.classList.toggle('con-linea', !!id);
      pintarFamilias(); pintar();
      if (push) {
        history.replaceState(null, '', id ? '#' + id : location.pathname + location.search);
        var top = root.querySelector('[data-toolbar]').getBoundingClientRect().top + window.scrollY - 70;
        if (window.scrollY > top) window.scrollTo({ top: top, behavior: 'smooth' });
      }
    }

    function coincide(p) {
      if (estado.linea && p.linea !== estado.linea) return false;
      if (estado.familia && p.familia !== estado.familia) return false;
      if (estado.formatos.length) {
        var fs = formatosDe(p);
        if (!estado.formatos.some(function (f) { return fs.indexOf(f) >= 0; })) return false;
      }
      if (estado.q) {
        var q = norm(estado.q).split(/\s+/);
        var texto = norm(p.nombre + ' ' + p.presentaciones.map(function (x) { return x.codigo; }).join(' '));
        if (!q.every(function (w) { return texto.indexOf(w) >= 0; })) return false;
      }
      return true;
    }

    function tarjeta(p, l) {
      var pres = p.presentaciones.filter(function (x) { return !estado.formatos.length || estado.formatos.indexOf(x.formato) >= 0; });
      var resumen = formatosDe(p).map(function (f) { return D.formatos[f]; }).join(' · ');
      return '<button type="button" class="pcard" data-slug="' + p.slug + '" style="--lc:' + l.color + '">' +
        '<span class="pcard-img">' + imagenHTML(p, 'pimg') + '</span>' +
        '<span class="pcard-body"><span class="pcard-name">' + esc(p.nombre) + '</span>' +
        '<span class="pcard-pres">' + esc(resumen) + '</span>' +
        '<span class="pcard-more">' + pres.length + (pres.length === 1 ? ' presentación' : ' presentaciones') + ' <b aria-hidden="true">→</b></span></span></button>';
    }

    function pintar() {
      var total = 0, html = '';
      D.lineas.forEach(function (l) {
        if (estado.linea && l.id !== estado.linea) return;
        var bloques = '';
        l.familias.forEach(function (f) {
          var ps = f.productos.filter(coincide);
          if (!ps.length) return;
          total += ps.length;
          bloques += '<div class="fam" id="fam-' + f.id + '"><h3 class="fam-title">' + esc(f.nombre) + ' <span>' + ps.length + '</span></h3>' +
            '<div class="pgrid">' + ps.map(function (p) { return tarjeta(p, l); }).join('') + '</div></div>';
        });
        if (!bloques) return;
        html += '<section class="lin-sec" id="linea-' + l.id + '" style="--lc:' + l.color + '">' +
          '<header class="lin-head"><span class="lin-head-rule"></span><div>' +
          '<h2>' + esc(l.nombre) + '</h2><p class="lin-head-concepto">' + esc(l.concepto) + '</p>' +
          '<p class="lin-head-desc">' + esc(l.descripcion) + '</p></div>' +
          '<span class="lin-head-count">' + l.total + ' productos</span></header>' + bloques + '</section>';
      });
      out.innerHTML = html || '<p class="cat-vacio">No encontramos productos con esos criterios. Probá con otro nombre o quitá algún filtro.</p>';
      var filtrado = estado.q || estado.formatos.length || estado.familia;
      conteo.textContent = filtrado
        ? total + (total === 1 ? ' producto encontrado' : ' productos encontrados')
        : total + ' productos' + (estado.linea ? ' en ' + D.porLinea[estado.linea].nombre : ' en 4 líneas comerciales');
    }

    out.addEventListener('click', function (e) {
      var c = e.target.closest('.pcard'); if (!c) return;
      abrirFicha(c.dataset.slug, true);
    });

    // -------------------------------------------------------------- ficha
    function abrirFicha(slug, push) {
      var p = D.porSlug[slug]; if (!p) return;
      var l = D.porLinea[p.linea];
      var fam = l.familias.filter(function (f) { return f.id === p.familia; })[0];
      var grupos = {};
      p.presentaciones.forEach(function (x) { (grupos[x.formato] = grupos[x.formato] || []).push(x); });
      var presHTML = D.formatosLista.filter(function (f) { return grupos[f.id]; }).map(function (f) {
        return '<div class="fpres-grupo"><h4>' + esc(f.nombre) + '</h4><ul>' + grupos[f.id].map(function (x) {
          return '<li><span>' + esc(x.etiqueta) + '</span><small>Cód. ' + esc(x.codigo) + '</small></li>';
        }).join('') + '</ul></div>';
      }).join('');
      var wa = 'https://api.whatsapp.com/send?phone=' + WA + '&text=' +
        encodeURIComponent('Hola! Quiero consultar por ' + p.nombre + ' Centurión.');
      dlg.style.setProperty('--lc', l.color);
      dlg.querySelector('[data-ficha]').innerHTML =
        '<div class="ficha-img">' + imagenHTML(p, 'fimg') + '</div>' +
        '<div class="ficha-body">' +
        '<p class="ficha-ruta"><a href="#' + l.id + '" data-volver="' + l.id + '">' + esc(l.nombre) + '</a> · ' + esc(fam ? fam.nombre : '') + '</p>' +
        '<h2 id="ficha-titulo">' + esc(p.nombre) + '</h2>' +
        (p.descripcion ? '<p class="ficha-desc">' + esc(p.descripcion) + '</p>' : '') +
        '<h3 class="ficha-sub">Presentaciones disponibles</h3>' + presHTML +
        (p.rnpa ? '<p class="ficha-extra">R.N.P.A. ' + esc(p.rnpa) + '</p>' : '') +
        '<div class="ficha-cta"><a class="btn btn-wa" target="_blank" rel="noopener" href="' + wa + '">Consultar por WhatsApp</a>' +
        '<a class="btn btn-outline" href="' + esc(url('formulario-de-contacto/?origen=productos')) + '">Solicitar catálogo</a></div>' +
        '</div>';
      if (!dlg.open) { if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', ''); }
      document.documentElement.classList.add('ficha-abierta');
      if (push) history.replaceState(null, '', '#producto-' + slug);
      track('ver_producto', { item_name: p.nombre, item_category: l.nombre });
    }

    function cerrarFicha() {
      if (dlg.open) { if (dlg.close) dlg.close(); else dlg.removeAttribute('open'); }
    }
    dlg.addEventListener('close', function () {
      document.documentElement.classList.remove('ficha-abierta');
      if (/^#producto-/.test(location.hash)) history.replaceState(null, '', estado.linea ? '#' + estado.linea : location.pathname + location.search);
    });
    dlg.addEventListener('click', function (e) {
      if (e.target === dlg || e.target.closest('[data-cerrar]')) { cerrarFicha(); return; }
      var v = e.target.closest('[data-volver]');
      if (v) { e.preventDefault(); cerrarFicha(); setLinea(v.dataset.volver, true); }
    });

    // --------------------------------------------------------------- hash
    function leerHash(inicial) {
      var h = decodeURIComponent(location.hash.replace(/^#/, ''));
      if (ALIAS[h]) { h = ALIAS[h]; history.replaceState(null, '', '#' + h); }
      if (/^producto-/.test(h)) {
        var p = D.porSlug[h.slice(9)];
        if (p) { if (inicial || !estado.linea) setLinea(null, false); abrirFicha(p.slug, false); return; }
        h = '';
      }
      if (D.porLinea[h]) {
        setLinea(h, false);
        if (inicial) requestAnimationFrame(function () {
          var t = root.querySelector('[data-toolbar]');
          window.scrollTo({ top: t.getBoundingClientRect().top + window.scrollY - 70 });
        });
      } else { setLinea(null, false); }
      cerrarFicha();
    }
    window.addEventListener('hashchange', function () { leerHash(false); });
  }

  // ================================================================== home
  function initCuentas(els) {
    cargarProductos().then(function (D) {
      els.forEach(function (el) {
        var k = el.dataset.cuenta;
        if (k === 'total') el.textContent = D.productos.length;
        else if (k === 'lineas') el.textContent = D.lineas.length;
        else if (D.porLinea[k]) el.textContent = D.porLinea[k].total;
      });
    }).catch(function (e) { console.error('Cuentas de productos:', e); });
  }

  // ======================================================== distribuidores
  function initComplementos(root) {
    getJSON('assets/data/complementos.json').then(function (d) {
      var grupos = d.grupos.filter(function (g) { return g.estado === 'activo'; });
      root.innerHTML = grupos.map(function (g) {
        var items = d.items.filter(function (i) { return i.grupo === g.id && i.estado === 'activo'; });
        if (!items.length) return '';
        return '<div class="sol-grupo" id="sol-' + g.id + '"><div class="sol-grupo-head"><h3>' + esc(g.nombre) + '</h3><p>' + esc(g.descripcion) + '</p></div>' +
          '<div class="sol-items">' + items.map(function (i) {
            return '<article class="pdv-card">' +
              '<div class="pdv-card-img"><img src="' + esc(url(i.imagen)) + '" alt="' + esc(i.nombre) + ' Centurión" loading="lazy"><span class="pdv-card-badge">' + esc(i.canal) + '</span></div>' +
              '<div class="pdv-card-body"><div class="pdv-card-title">' + esc(i.nombre) + '</div>' +
              '<div class="pdv-card-desc">' + esc(i.descripcion) + '</div>' +
              '<div class="pdv-card-tags">' + (i.tags || []).map(function (t) { return '<span class="pdv-tag">' + esc(t) + '</span>'; }).join('') + '</div>' +
              '<div class="pdv-card-actions"><a href="' + esc(url(i.ficha)) + '" class="btn btn-primary btn-sm">Ver detalles</a>' +
              '<a href="#formulario" class="pdv-card-cta">Consultar &#8594;</a></div></div></article>';
          }).join('') + '</div></div>';
      }).join('');
    }).catch(function (e) { console.error('Complementos comerciales:', e); });
  }

  function init() {
    var cat = document.getElementById('catalogo');
    if (cat) initProductos(cat);
    var cuentas = document.querySelectorAll('[data-cuenta]');
    if (cuentas.length) initCuentas(Array.prototype.slice.call(cuentas));
    var comp = document.querySelector('[data-complementos]');
    if (comp) initComplementos(comp);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
