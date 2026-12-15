<script lang="ts">
	import Foto from './Foto.svelte';
	import { episodioPorId, recencia, rotuloRelativo, seriePorId, temRoteiro } from '../auxiliar';
	import {
		episodioLiberado,
		navegar,
		progresso,
		serieLiberada,
		estado
	} from '../estado.svelte';
	import { roteiros, series, type Tentativa } from '../types';

	let aba = $state<'desenvolvimento' | 'atividade'>('desenvolvimento');
	let historicoAberto = $state<Record<string, boolean>>({});

	// Competência registrada para o histórico semeado (a2) conforme a leitura dos dados.
	const COMPETENCIA_SEM_ROTEIRO: Record<string, string> = { a2: 'Escuta ativa' };

	function competenciaDe(episodioId: string): string {
		if (temRoteiro(episodioId)) return roteiros[episodioId].competencia;
		return COMPETENCIA_SEM_ROTEIRO[episodioId] ?? '—';
	}

	function podePraticar(episodioId: string): boolean {
		const alvo = episodioPorId(episodioId);
		if (!alvo || !temRoteiro(episodioId)) return false;
		return serieLiberada(alvo.serie.id) && episodioLiberado(alvo.serie.id, episodioId);
	}

	// Aba Meu desenvolvimento
	const comTentativas = $derived.by(() => {
		const p = progresso();
		return Object.entries(p.tentativas)
			.filter(([, lista]) => lista.length > 0)
			.map(([eid, lista]) => {
				const alvo = episodioPorId(eid);
				return {
					id: eid,
					tentativas: [...lista].sort((x, y) => x.quando - y.quando) as Tentativa[],
					tituloEpisodio: alvo?.episodio.titulo ?? eid,
					tituloSerie: alvo?.serie.titulo ?? ''
				};
			});
	});

	// Aba Minha atividade
	const p = $derived(progresso());

	const emAndamento = $derived.by(() => {
		const lista = seriesDisponiveisEmAndamento();
		return lista;
	});

	function seriesDisponiveisEmAndamento() {
		const perfil = estado.perfil;
		const ordem = recencia[perfil] ?? {};
		return series
			.filter((s) => {
				const liberada = serieLiberada(s.id);
				const feitos = p.serieConcluidos[s.id] ?? [];
				return liberada && feitos.length > 0 && feitos.length < s.episodios.length;
			})
			.sort((x, y) => (ordem[x.id] ?? 99) - (ordem[y.id] ?? 99));
	}

	const episodiosUnicos = $derived(
		new Set(Object.values(p.serieConcluidos).flat()).size
	);

	const minutosEstimados = $derived(
		Object.values(p.minutos).reduce((total, m) => total + m, 0)
	);

const concluidasHistorico = $derived.by(() => {
		return series
			.map((s) => ({ serie: s, feitos: p.serieConcluidos[s.id] ?? [] }))
			.filter(({ feitos }) => feitos.length > 0)
			.sort((x, y) => y.feitos.length - x.feitos.length);
	});

	function destinoRetomada(serieId: string): string | null {
		const s = seriePorId(serieId);
		if (!s) return null;
		const feitos = new Set(p.serieConcluidos[serieId] ?? []);
		const pendente = s.episodios.find((e) => !feitos.has(e.id));
		return pendente ? pendente.id : null;
	}
</script>

<section class="largura" style="padding:36px 0 56px">
	<h1 class="secao-titulo">Minha jornada</h1>

	<div class="abas" role="tablist" aria-label="Abas da jornada">
		<button
			type="button"
			role="tab"
			aria-selected={aba === 'desenvolvimento'}
			onclick={() => (aba = 'desenvolvimento')}
		>
			Meu desenvolvimento
		</button>
		<button type="button" role="tab" aria-selected={aba === 'atividade'} onclick={() => (aba = 'atividade')}>
			Minha atividade
		</button>
	</div>

	{#if aba === 'desenvolvimento'}
		<div role="tabpanel" aria-label="Meu desenvolvimento">
			<p class="legenda-suave">
				Comparação privada entre tentativas, sem notas. A devolutiva do protótipo é uma simulação por
				regras e não avalia emoção nem competência.
			</p>

			{#if comTentativas.length === 0}
				<div class="caixa" style="padding:28px">
					<h2 style="margin:0 0 8px">Comece com uma prática</h2>
					<p class="legenda-suave" style="margin:0">
						Quando você responder a um episódio com roteiro, a comparação entre tentativas aparece
						aqui. Veja o catálogo em <a href="#/explorar">Explorar</a>.
					</p>
				</div>
			{:else}
				{#each comTentativas as item (item.id)}
					{@const primeira = item.tentativas[0]}
					{@const ultima = item.tentativas[item.tentativas.length - 1]}
					<article class="caixa" style="padding:20px 22px;margin-bottom:16px">
						<header style="display:flex;align-items:baseline;gap:12px;flex-wrap:wrap">
							<h2 style="margin:0;font-size:22px">{item.tituloEpisodio}</h2>
							<span class="legenda-suave">
								{item.tituloSerie} · Competência: {competenciaDe(item.id)}
							</span>
						</header>

						{#if item.tentativas.length === 1}
							<div class="balao" style="margin-top:14px">
								<p class="legenda-suave" style="margin:0 0 6px">Tentativa · {rotuloRelativo(primeira.quando)}</p>
								<p style="margin:0">“{primeira.texto}”</p>
								<p class="legenda-suave" style="margin:8px 0 0">{primeira.orientacao}</p>
							</div>
							<p class="legenda-suave" style="margin:12px 0 0">
								Há uma tentativa registrada. Repita o episódio para comparar tentativas.
							</p>
						{:else}
							<div style="display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px">
								<div class="balao">
									<p class="legenda-suave" style="margin:0 0 6px">Primeira tentativa · {rotuloRelativo(primeira.quando)}</p>
									<p style="margin:0">“{primeira.texto}”</p>
								</div>
								<div class="balao">
									<p class="legenda-suave" style="margin:0 0 6px">Última tentativa · {rotuloRelativo(ultima.quando)}</p>
									<p style="margin:0">“{ultima.texto}”</p>
								</div>
							</div>
							<p style="margin:12px 0 0">
								<strong>Comentário descritivo:</strong> {ultima.orientacao}
							</p>
						{/if}

						{#if historicoAberto[item.id]}
							<div style="margin-top:14px">
								<h3 style="margin:0 0 8px;font-size:17px">Histórico de tentativas</h3>
								{#each item.tentativas as t, i (t.quando)}
									<p class="legenda-suave" style="margin:4px 0">
										{i + 1}. {rotuloRelativo(t.quando)} — “{t.texto}” · {t.orientacao}
									</p>
								{/each}
							</div>
						{/if}

						<div style="display:flex;gap:12px;flex-wrap:wrap;margin-top:16px">
							<button
								type="button"
								aria-expanded={historicoAberto[item.id] ?? false}
								onclick={() => (historicoAberto[item.id] = !(historicoAberto[item.id] ?? false))}
							>
								{historicoAberto[item.id] ? 'Ocultar histórico' : 'Ver histórico'}
							</button>
							{#if podePraticar(item.id)}
								<button type="button" class="botao-solido" onclick={() => navegar(`/episodio/${item.id}`)}>
									Praticar novamente
								</button>
							{/if}
						</div>
					</article>
				{/each}
			{/if}
		</div>
	{:else}
		<div role="tabpanel" aria-label="Minha atividade">
			<p class="legenda-suave">
				Somente atividades e progresso. Esta aba nunca mostra respostas, competências nem avaliações.
			</p>

			<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:18px 0 26px">
				<div class="caixa metrica">
					<span class="numero">{emAndamento.length}</span>
					<p class="legenda-suave" style="margin:0">Séries em andamento</p>
				</div>
				<div class="caixa metrica">
					<span class="numero">{episodiosUnicos}</span>
					<p class="legenda-suave" style="margin:0">Episódios únicos concluídos</p>
				</div>
				<div class="caixa metrica">
					<span class="numero">{minutosEstimados}</span>
					<p class="legenda-suave" style="margin:0">Minutos estimados de conteúdo</p>
				</div>
			</div>

			<h2 class="secao-titulo" style="font-size:22px">Continue de onde parou</h2>
			{#if emAndamento.length === 0}
				<p class="legenda-suave">Nenhuma série em andamento agora.</p>
			{:else}
				{#each emAndamento as serie (serie.id)}
					{@const feitos = p.serieConcluidos[serie.id] ?? []}
					{@const percentual = Math.round((feitos.length / serie.episodios.length) * 100)}
					<div class="lista-linha">
						<span class="miniatura"><Foto src={serie.capa} alt="" /></span>
						<div style="flex:1">
							<strong>{serie.titulo}</strong>
							<p class="legenda-suave" style="margin:2px 0 6px">{feitos.length} de {serie.episodios.length} episódios</p>
							<div class="barra-progresso" role="img" aria-label="{percentual}% concluído">
								<span style="width:{percentual}%"></span>
							</div>
						</div>
						{#if destinoRetomada(serie.id)}
							<button type="button" class="botao-solido" onclick={() => navegar(`/episodio/${destinoRetomada(serie.id)}`)}>
								Retomar
							</button>
						{:else}
							<a class="botao-solido" style="display:inline-block" href="#/serie/{serie.id}">Ver série</a>
						{/if}
					</div>
				{/each}
			{/if}

			<h2 class="secao-titulo" style="font-size:22px;margin-top:30px">Histórico de conclusões</h2>
			{#if concluidasHistorico.length === 0}
				<p class="legenda-suave">Nada concluído ainda.</p>
			{:else}
				{#each concluidasHistorico as item (item.serie.id)}
					<p style="margin:6px 0">
						<strong>{item.serie.titulo}</strong>
						<span class="legenda-suave">
							— {item.feitos.length} de {item.serie.episodios.length} episódios:
							{item.feitos.map((eid) => item.serie.episodios.find((e) => e.id === eid)?.titulo).join(', ')}
						</span>
					</p>
				{/each}
			{/if}
		</div>
	{/if}
</section>

<style>
	/* Métricas da jornada usam o tema escuro (as regras globais são do tema claro da administração). */
	.metrica .numero {
		color: var(--texto);
	}
	.metrica .legenda-suave {
		color: var(--texto-suave);
	}
</style>
