<script lang="ts">
	import { untrack } from 'svelte';
	import Foto from './Foto.svelte';
	import { avaliar, type Avaliacao } from '../motor';
	import { episodioPorId, sinopseEpisodio, temRoteiro } from '../auxiliar';
	import { roteiros, type Roteiro } from '../types';
	import {
		concluirEpisodio,
		episodioLiberado,
		estado,
		navegar,
		progresso,
		registrarTentativa,
		salvarRascunho,
		serieLiberada
	} from '../estado.svelte';

	let { id }: { id: string } = $props();

	type Etapa = 'Apresentacao' | 'Cena' | 'Resposta' | 'Devolutiva' | 'Fechamento';
	const ORDEM: Etapa[] = ['Apresentacao', 'Cena', 'Resposta', 'Devolutiva', 'Fechamento'];
	const ROTULOS: Record<Etapa, string> = {
		Apresentacao: 'Apresentação',
		Cena: 'Cena',
		Resposta: 'Sua resposta',
		Devolutiva: 'Devolutiva',
		Fechamento: 'Fechamento'
	};

	const fotoMentor: Record<string, string> = {
		Marina: '/fotos/mentora.png',
		Rafael: '/fotos/gestor.png'
	};

	const alvo = $derived(episodioPorId(id));
	const serie = $derived(alvo?.serie ?? null);
	const episodio = $derived(alvo?.episodio ?? null);
	const roteiro: Roteiro | undefined = $derived(temRoteiro(id) ? roteiros[id] : undefined);
	const indice = $derived(serie ? serie.episodios.findIndex((e) => e.id === id) + 1 : 0);

	const acessoNegado = $derived.by(() => {
		if (!serie) return null;
		if (!serieLiberada(serie.id)) return 'Esta série não está liberada para o seu grupo.';
		if (!episodioLiberado(serie.id, id)) {
			return 'Série de ordem sequencial: conclua os episódios anteriores antes deste.';
		}
		return null;
	});

	let etapa = $state<Etapa>('Apresentacao');
	let maxAtingida = $state(0);
	let resposta = $state('');
	let modoFala = $state(false);
	let devolutiva = $state<Avaliacao | null>(null);
	let avisoRever = $state(false);
	let concluido = $state(false);
	let retomada = $state<string | null>(null);

	// Reinicia a tela ao trocar de episódio, retomando rascunho salvo.
	$effect(() => {
		const episodioId = id;
		untrack(() => {
			const r = progresso().rascunho[episodioId];
			concluido = false;
			devolutiva = null;
			modoFala = false;
			avisoRever = false;
			if (r) {
				resposta = r.texto;
				const destino: Etapa =
					r.etapa === 'Apresentacao' || r.etapa === 'Cena' || r.etapa === 'Fechamento'
						? (r.etapa as Etapa)
						: 'Resposta';
				etapa = destino;
				maxAtingida = Math.max(ORDEM.indexOf(destino), 0);
				retomada = `Retomada: você parou na etapa ${ROTULOS[destino]}${
					r.texto.trim() ? ' e o rascunho de resposta foi preservado' : ''
				}.`;
			} else {
				resposta = '';
				etapa = 'Apresentacao';
				maxAtingida = 0;
				retomada = null;
			}
		});
	});

	function irParaEtapa(destino: Etapa): void {
		etapa = destino;
		maxAtingida = Math.max(maxAtingida, ORDEM.indexOf(destino));
		avisoRever = false;
	}

	function avancar(): void {
		const i = ORDEM.indexOf(etapa);
		if (i < ORDEM.length - 1) irParaEtapa(ORDEM[i + 1]);
	}

	function voltar(): void {
		const i = ORDEM.indexOf(etapa);
		if (i > 0) irParaEtapa(ORDEM[i - 1]);
	}

	function podeIrPara(destino: Etapa): boolean {
		return ORDEM.indexOf(destino) <= maxAtingida;
	}

	function rever(): void {
		avisoRever = true;
	}

	function simularTranscricao(): void {
		if (roteiro) resposta = roteiro.exemplo;
	}

	function enviar(): void {
		if (!roteiro) return;
		const texto = resposta.trim();
		if (!texto) return;
		const a = avaliar(roteiro, texto);
		registrarTentativa(id, {
			texto,
			quando: Date.now(),
			orientacao: a.orientacoes.length > 0 ? a.orientacoes.join(' ') : a.proximo,
			trecho: a.trecho
		});
		devolutiva = a;
		irParaEtapa('Devolutiva');
	}

	function concluir(): void {
		if (!serie || !episodio) return;
		concluirEpisodio(serie.id, id, episodio.minutos);
		concluido = true;
	}

	function repetir(): void {
		resposta = '';
		devolutiva = null;
		concluido = false;
		maxAtingida = 0;
		avisoRever = false;
		etapa = 'Apresentacao';
	}

	function salvarSair(): void {
		salvarRascunho(id, etapa, resposta.trim());
		if (serie) navegar(`/serie/${serie.id}`);
	}
</script>

{#if !serie || !episodio}
	<section class="largura" style="padding:48px 0">
		<h1>Episódio não encontrado</h1>
		<a href="#/inicio">Voltar ao início</a>
	</section>
{:else if acessoNegado}
	<section class="largura" style="padding:48px 0">
		<h1>{episodio.titulo}</h1>
		<p class="legenda-suave">{acessoNegado}</p>
		<a class="botao-solido" style="display:inline-block" href="#/serie/{serie.id}">Voltar à série</a>
	</section>
{:else if !roteiro}
	<section class="largura" style="padding:40px 0 56px">
		<p class="legenda-suave" style="margin:0">
			<a href="#/serie/{serie.id}">{serie.titulo}</a> · Episódio {indice} · {episodio.minutos} min
		</p>
		<h1>{episodio.titulo}</h1>
		<div class="caixa" style="padding:24px;max-width:720px">
			<p style="margin:0 0 10px">{sinopseEpisodio(id)}</p>
			<p class="legenda-suave" style="margin:0">
				Prévia do P0 — este episódio ainda não tem roteiro de prática no protótipo. Nada é
				registrado como conclusão.
			</p>
		</div>
		<p style="margin-top:22px">
			<a class="botao-solido" style="display:inline-block" href="#/serie/{serie.id}">Voltar à série</a>
		</p>
	</section>
{:else}
	<header class="cabecalho-episodio">
		<div class="largura" style="display:flex;align-items:center;justify-content:space-between;gap:16px">
			<p class="legenda-suave" style="margin:0">
				<a href="#/serie/{serie.id}">{serie.titulo}</a>
				<span aria-hidden="true"> · </span>
				Episódio {indice} — {episodio.titulo} · {episodio.minutos} min
			</p>
			<button type="button" class="botao-solido" onclick={salvarSair}>Salvar e sair</button>
		</div>
	</header>

	{#if retomada}
		<p class="largura" role="status" style="margin:14px 3vw 0;padding:0">
			<span class="selo">Retomada</span>
			{retomada}
		</p>
	{/if}

	{#if etapa === 'Apresentacao'}
		<section aria-labelledby="t-apresentacao">
			<h2 id="t-apresentacao" class="visually-hidden">Apresentação</h2>
			<div class="foto-larga" style="min-height:58vh">
				<Foto src={roteiro.foto} alt="Fotografia da cena do episódio" />
				<div class="foto-legenda">{roteiro.intro}</div>
			</div>
			{#if avisoRever}
				<p class="largura legenda-suave" role="status" style="padding-top:10px">
					Rever: sem vídeo real no protótipo, o conteúdo é reapresentado.
				</p>
			{/if}
			<div class="largura" style="display:flex;gap:12px;padding:18px 3vw 26px">
				<button type="button" onclick={rever}>Rever</button>
				<button type="button" class="botao-solido" onclick={avancar}>Avançar</button>
			</div>
		</section>
	{:else if etapa === 'Cena'}
		<section aria-labelledby="t-cena">
			<h2 id="t-cena" class="visually-hidden">Cena</h2>
			<div class="foto-larga" style="min-height:58vh">
				<Foto src={roteiro.foto} alt="Fotografia da cena do episódio" />
				<div class="foto-legenda">{roteiro.cena}</div>
			</div>
			{#if avisoRever}
				<p class="largura legenda-suave" role="status" style="padding-top:10px">
					Rever: sem vídeo real no protótipo, o conteúdo é reapresentado.
				</p>
			{/if}
			<div class="largura" style="display:flex;gap:12px;padding:18px 3vw 26px">
				<button type="button" onclick={voltar}>Voltar</button>
				<button type="button" onclick={rever}>Rever</button>
				<button type="button" class="botao-solido" onclick={avancar}>Avançar</button>
			</div>
		</section>
	{:else if etapa === 'Resposta'}
		<section class="duas-colunas" aria-labelledby="t-resposta">
			<h2 id="t-resposta" class="visually-hidden">Sua resposta</h2>
			<div class="foto-larga">
				<Foto src={fotoMentor[estado.perfil]} alt="Fotografia da mentora" />
				<div class="foto-legenda">{roteiro.pergunta}</div>
			</div>
			<div class="painel-marfim">
				<h2>Sua resposta</h2>
				<p style="margin:0">{roteiro.pergunta}</p>

				<div role="group" aria-label="Modo de resposta" class="filtros" style="margin:0">
					<button type="button" class="filtro" aria-pressed={!modoFala} onclick={() => (modoFala = false)}>
						Escrever
					</button>
					<button type="button" class="filtro" aria-pressed={modoFala} onclick={() => (modoFala = true)}>
						Falar (simulação)
					</button>
				</div>

				{#if modoFala}
					<p class="legenda-suave" style="margin:0;color:rgba(34,28,22,0.65)">
						Modo fala é uma simulação do protótipo: não há microfone nem envio de áudio.
					</p>
					<button type="button" onclick={simularTranscricao}>Simular transcrição</button>
				{/if}

				<label for="campo-resposta" style="font-weight:600">Texto do seu turno na conversa</label>
				<textarea
					id="campo-resposta"
					bind:value={resposta}
					placeholder="Escreva como você responderia na cena"
				></textarea>

				<p class="legenda-suave" style="margin:0;color:rgba(34,28,22,0.65)">
					Sua resposta fica no seu navegador. A administração não vê respostas individuais.
				</p>

				<div style="display:flex;gap:12px;flex-wrap:wrap">
					<button type="button" onclick={voltar}>Voltar</button>
					<button type="button" class="botao-solido" disabled={!resposta.trim()} onclick={enviar}>
						Enviar resposta
					</button>
				</div>
			</div>
		</section>
	{:else if etapa === 'Devolutiva' && devolutiva}
		<section class="duas-colunas" aria-labelledby="t-devolutiva">
			<h2 id="t-devolutiva" class="visually-hidden">Devolutiva</h2>
			<div class="foto-larga">
				<Foto src={fotoMentor[estado.perfil]} alt="Fotografia da mentora" />
				<div class="foto-legenda">Devolutiva da mentora · simulação por regras</div>
			</div>
			<div class="painel-marfim">
				<h2>Devolutiva da mentora</h2>
				<p class="legenda-suave" style="margin:0;color:rgba(34,28,22,0.65)">
					Simulação por regras do protótipo — sem inferir emoção nem competência.
				</p>

				<p style="margin:0"><strong>Trecho do seu texto enviado:</strong></p>
				<blockquote>“{devolutiva.trecho}”</blockquote>

				<p style="margin:0"><strong>Orientação:</strong></p>
				<ul style="margin:0;padding-left:20px">
					{#if devolutiva.orientacoes.length > 0}
						{#each devolutiva.orientacoes as orientacao (orientacao)}
							<li>{orientacao}</li>
						{/each}
					{:else}
						<li>{roteiro.neutra}</li>
					{/if}
				</ul>

				<p style="margin:0"><strong>Próxima sugestão:</strong> {devolutiva.proximo}</p>

				<div style="display:flex;gap:12px;flex-wrap:wrap">
					<button type="button" onclick={() => irParaEtapa('Resposta')}>Reformular resposta</button>
					<button type="button" class="botao-solido" onclick={() => irParaEtapa('Fechamento')}>
						Seguir para o fechamento
					</button>
				</div>
				<p class="legenda-suave" style="margin:0;color:rgba(34,28,22,0.65)">
					A tentativa enviada fica registrada em Minha jornada, mesmo se você reformular.
				</p>
			</div>
		</section>
	{:else if etapa === 'Fechamento'}
		<section aria-labelledby="t-fechamento">
			<h2 id="t-fechamento" class="visually-hidden">Fechamento</h2>
			<div class="foto-larga" style="min-height:50vh">
				<Foto src={roteiro.foto} alt="Fotografia da cena do episódio" />
				<div class="foto-legenda">{roteiro.fim}</div>
			</div>
			<div class="largura" style="padding:20px 3vw 26px">
				{#if concluido}
					<div class="caixa" style="padding:20px;max-width:720px" role="status">
						<h2 style="margin:0 0 8px">Episódio concluído</h2>
						<p class="legenda-suave" style="margin:0 0 14px">
							O episódio foi contabilizado uma vez, com {episodio.minutos} min de conteúdo estimado.
							A devolutiva é uma simulação por regras e não avalia você.
						</p>
						<div style="display:flex;gap:12px;flex-wrap:wrap">
							<a class="botao-solido" style="display:inline-block" href="#/serie/{serie.id}">Voltar à série</a>
							<button type="button" onclick={repetir}>Repetir episódio</button>
						</div>
					</div>
				{:else}
					<div style="display:flex;gap:12px;flex-wrap:wrap">
						<button type="button" onclick={voltar}>Voltar</button>
						<button type="button" class="botao-solido" onclick={concluir}>Concluir episódio</button>
					</div>
				{/if}
			</div>
		</section>
	{/if}

	<nav class="etapas" aria-label="Etapas do episódio">
		{#each ORDEM as e, i (e)}
			<button
				type="button"
				class="etapa-marcador"
				class:concluida={i < ORDEM.indexOf(etapa)}
				aria-current={e === etapa ? 'step' : undefined}
				disabled={!podeIrPara(e) && e !== etapa}
				onclick={() => irParaEtapa(e)}
			>
				{i + 1}. {ROTULOS[e]}
			</button>
		{/each}
	</nav>
{/if}

<style>
	.cabecalho-episodio {
		border-bottom: 1px solid var(--borda);
		background: rgba(0, 0, 0, 0.4);
		padding: 12px 0;
	}
	/* Etapas sempre visíveis na base da tela durante o episódio. */
	.etapas {
		position: sticky;
		bottom: 0;
		background: rgba(10, 9, 8, 0.92);
		backdrop-filter: blur(4px);
		z-index: 20;
	}
	.visually-hidden {
		position: absolute;
		width: 1px;
		height: 1px;
		overflow: hidden;
		clip: rect(0 0 0 0);
		white-space: nowrap;
	}
	.painel-marfim button {
		color: #221c16;
		border-color: rgba(34, 28, 22, 0.4);
	}
	.painel-marfim .filtro[aria-pressed='true'] {
		background: var(--ambar);
		color: #100f0e;
		border-color: var(--ambar);
		font-weight: 600;
	}
	.painel-marfim blockquote {
		margin: 0;
		padding: 10px 14px;
		border-left: 3px solid var(--ambar);
		background: #fff;
		border-radius: 8px;
	}
</style>
