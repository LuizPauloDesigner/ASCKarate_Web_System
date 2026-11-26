/* Confirmações, contador de caracteres e prévia da capa. */
(function () {
  'use strict';
  document.addEventListener('submit', function (e) {
    var pergunta = e.target.getAttribute('data-confirmar');
    if (pergunta && !window.confirm(pergunta)) e.preventDefault();
  });
  document.querySelectorAll('[data-contador]').forEach(function (campo) {
    var saida = document.getElementById(campo.getAttribute('data-contador'));
    function contar() { saida.textContent = campo.value.length; }
    campo.addEventListener('input', contar);
    contar();
  });
  document.querySelectorAll('input[data-previa]').forEach(function (campo) {
    campo.addEventListener('change', function () {
      var img = document.getElementById(campo.getAttribute('data-previa'));
      if (!campo.files[0]) return;
      img.src = URL.createObjectURL(campo.files[0]);
      img.hidden = false;
    });
  });
})();
