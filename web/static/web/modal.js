(function () {
    'use strict';

    const modal = document.getElementById('modal-detalhes');
    if (!modal) {
        return;
    }

    const btnFechar = document.getElementById('modal-detalhes-fechar');
    const elTipo = document.getElementById('modal-detalhes-tipo');
    const elArea = document.getElementById('modal-detalhes-area');
    const elAreaCor = document.getElementById('modal-detalhes-area-cor');
    const elAreaNome = document.getElementById('modal-detalhes-area-nome');
    const elStatus = document.getElementById('modal-detalhes-status');
    const elExtraBadge = document.getElementById('modal-detalhes-extra-badge');
    const elTitulo = document.getElementById('modal-detalhes-titulo');
    const elMeta = document.getElementById('modal-detalhes-meta');
    const elLinkBox = document.getElementById('modal-detalhes-link-box');
    const elLinkConteudo = document.getElementById('modal-detalhes-link-conteudo');
    const elDescricao = document.getElementById('modal-detalhes-descricao');
    const elAcoesStatus = document.getElementById('modal-detalhes-acoes-status');
    const elBtnEditar = document.getElementById('modal-detalhes-editar');
    const elFormExcluir = document.getElementById('modal-detalhes-excluir-form');
    const elCsrf = document.getElementById('modal-detalhes-csrf');
    const elNext = document.getElementById('modal-detalhes-next');

    let ultimoFoco = null;

    function obterCsrfToken() {
        const inputToken = document.querySelector('input[name="csrfmiddlewaretoken"]');
        if (inputToken && inputToken.value) {
            return inputToken.value;
        }
        const match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]+)/);
        return match ? decodeURIComponent(match[1]) : '';
    }

    function criarFormularioStatus(actionUrl, opcao, nextUrl, csrfToken) {
        const form = document.createElement('form');
        form.method = 'post';
        form.action = actionUrl;
        form.className = 'inline-form';

        const inputCsrf = document.createElement('input');
        inputCsrf.type = 'hidden';
        inputCsrf.name = 'csrfmiddlewaretoken';
        inputCsrf.value = csrfToken;

        const inputStatus = document.createElement('input');
        inputStatus.type = 'hidden';
        inputStatus.name = 'status';
        inputStatus.value = opcao.valor;

        const inputNext = document.createElement('input');
        inputNext.type = 'hidden';
        inputNext.name = 'next';
        inputNext.value = nextUrl;

        const btn = document.createElement('button');
        btn.type = 'submit';
        btn.className = 'btn btn-sm ' + (opcao.classe || 'btn-outline');
        btn.textContent = opcao.rotulo;

        form.appendChild(inputCsrf);
        form.appendChild(inputStatus);
        form.appendChild(inputNext);
        form.appendChild(btn);

        return form;
    }

    function abrirModal(card) {
        const d = card.dataset;
        const csrfToken = obterCsrfToken();
        const nextUrl = d.nextUrl || (window.location.pathname + window.location.search);

        ultimoFoco = document.activeElement;

        elTipo.textContent = d.modalTipo || 'Detalhes';
        elTitulo.textContent = d.modalTitulo || '';
        elStatus.textContent = d.modalStatus || '';

        if (d.modalAreaNome) {
            elAreaNome.textContent = d.modalAreaNome;
            elAreaCor.style.backgroundColor = d.modalAreaCor || '#2563eb';
            elArea.hidden = false;
        } else {
            elArea.hidden = true;
        }

        if (d.modalExtraBadge) {
            elExtraBadge.textContent = d.modalExtraBadge;
            elExtraBadge.hidden = false;
        } else {
            elExtraBadge.hidden = true;
        }

        if (d.modalMeta) {
            elMeta.textContent = d.modalMeta;
            elMeta.hidden = false;
        } else {
            elMeta.hidden = true;
        }

        if (d.modalLink) {
            elLinkConteudo.innerHTML = '';
            const valor = d.modalLink.trim();
            if (/^https?:\/\//i.test(valor)) {
                const link = document.createElement('a');
                link.href = valor;
                link.target = '_blank';
                link.rel = 'noopener noreferrer';
                link.textContent = valor;
                elLinkConteudo.appendChild(link);
            } else {
                elLinkConteudo.textContent = valor;
            }
            elLinkBox.hidden = false;
        } else {
            elLinkBox.hidden = true;
        }

        const descricao = (d.modalDescricao || '').trim();
        if (descricao) {
            elDescricao.textContent = descricao;
            elDescricao.classList.remove('modal-descricao-vazia');
        } else {
            elDescricao.textContent = 'Nenhuma descrição informada.';
            elDescricao.classList.add('modal-descricao-vazia');
        }

        // Botões de status dentro do pop-up
        elAcoesStatus.innerHTML = '';
        if (d.modalStatusUrl && d.modalStatusOpcoes) {
            try {
                const opcoes = JSON.parse(d.modalStatusOpcoes);
                opcoes.forEach(function (opcao) {
                    if (opcao.valor !== d.modalStatusAtual) {
                        elAcoesStatus.appendChild(
                            criarFormularioStatus(d.modalStatusUrl, opcao, nextUrl, csrfToken)
                        );
                    }
                });
            } catch (e) {
                console.error('Erro ao ler opções de status do modal:', e);
            }
        }

        // Botão Editar
        if (d.modalEditarUrl) {
            elBtnEditar.href = d.modalEditarUrl;
            elBtnEditar.hidden = false;
        } else {
            elBtnEditar.hidden = true;
        }

        // Formulário Excluir
        if (d.modalExcluirUrl) {
            elFormExcluir.action = d.modalExcluirUrl;
            elCsrf.value = csrfToken;
            elNext.value = nextUrl;
            elFormExcluir.dataset.confirmMensagem =
                d.modalConfirmExcluir || ('Tem certeza que deseja excluir "' + (d.modalTitulo || 'este item') + '"?');
            elFormExcluir.hidden = false;
        } else {
            elFormExcluir.hidden = true;
        }

        modal.hidden = false;
        modal.setAttribute('aria-hidden', 'false');
        document.body.classList.add('modal-open');
        btnFechar.focus();
    }

    function fecharModal() {
        if (modal.hidden) {
            return;
        }
        modal.hidden = true;
        modal.setAttribute('aria-hidden', 'true');
        document.body.classList.remove('modal-open');
        if (ultimoFoco && typeof ultimoFoco.focus === 'function') {
            ultimoFoco.focus();
        }
    }

    // Isola cliques em botões, links ou formulários rápidos dentro dos cards
    document.addEventListener('click', function (event) {
        const alvoInterativo = event.target.closest('button, a, form, input, select, textarea, [data-no-modal]');
        const card = event.target.closest('[data-modal-card]');

        if (alvoInterativo && card && alvoInterativo !== card) {
            event.stopPropagation();
            return;
        }

        if (card) {
            abrirModal(card);
        }
    });

    // Suporte a teclado (Enter / Espaço) no article clicável
    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape' && !modal.hidden) {
            fecharModal();
            return;
        }

        if ((event.key === 'Enter' || event.key === ' ') && document.activeElement) {
            const card = document.activeElement.closest('[data-modal-card]');
            if (card && document.activeElement === card) {
                event.preventDefault();
                abrirModal(card);
            }
        }
    });

    btnFechar.addEventListener('click', fecharModal);

    modal.addEventListener('click', function (event) {
        if (event.target === modal) {
            fecharModal();
        }
    });

    elFormExcluir.addEventListener('submit', function (event) {
        const msg = elFormExcluir.dataset.confirmMensagem || 'Deseja realmente excluir este item?';
        if (!window.confirm(msg)) {
            event.preventDefault();
        }
    });
})();