// Menu do celular
document.getElementById('menu-botao')?.addEventListener('click', function () {
  document.getElementById('menu').classList.toggle('aberto');
});

// Mensagens de sucesso somem sozinhas depois de 5 segundos
setTimeout(function () {
  document.querySelectorAll('.alerta-success').forEach(function (a) { a.remove(); });
}, 5000);
