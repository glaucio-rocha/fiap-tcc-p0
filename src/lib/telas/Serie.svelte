<script lang="ts">
	import Foto from './Foto.svelte';
	import { seriePorId, sinopseSerie, temRoteiro } from '../auxiliar';
	import {
		concluidosNaSerie,
		episodioLiberado,
		estado,
		pendenteNaSerie,
		serieLiberada
	} from '../estado.svelte';

	let { id }: { id: string } = $props();

	const serie = $derived(seriePorId(id));
	const liberada = $derived(serie ? serieLiberada(serie.id) : false);
	const feitos = $derived(serie ? concluidosNaSerie(serie.id) : []);
	const pendente = $derived(serie ? pendenteNaSerie(serie.id) : null);

	const rascunho = $derived.by(() => {
		if (!serie || !pendente) return null;
		const r = estado.progresso[estado.perfil].rascunho[pendente];
		return r ?? null;
	});

	function estadoEpisodio(episodioId: string): { rotulo: string; classe: string; liberado: boolean } {
		if (feitos.includes(episodioId)) return { rotulo: 'Concluído', classe: 'concluido', liberado: true };
		const liberado = serie ? episodioLiberado(serie.id, episodioId) : false;
		if (!liberado) return { rotulo: 'Bloqueado — conclua os anteriores', classe: 'bloqueado', liberado: false };
		if (episodioId === pendente) return { rotulo: serie?.ordem === 'sequencial' ? 'Próximo' : 'Disponível', classe: 'pendente', liberado: true };
		return { rotulo: 'Disponível', classe: 'pendente', liberado: true };
	}

	const etiquetasEtapa: Record<string, string> = {
		Apresentacao: 'Apresentação',
		Cena: 'Cena',
		Resposta: 'Sua resposta',
		Devolutiva: 'Devolutiva',
		Fechamento: 'Fechamento'
	};
</script>

{#if !serie}
	<section class="largura" style="padding:48px 0">
		<h1>Série não encontrada</h1>
		<a href="#/explorar">Voltar ao catálogo</a>
	</section>
{:else if !liberada}
	<section class="largura" style="padding:48px 0">
		<h1>{serie.titulo}</h1>
		<p class="legenda-suave">Esta série não está disponível para o seu grupo. Veja o catálogo em <a href="#/explorar">Explorar</a>.</p>
	</section>
{:else}
	<section class="hero" style="min-height:34vh">
		<div class="hero-imagem">
			<Foto src={serie.capa} alt="Capa da série {serie.titulo}" />
		</div>
		<div class="hero-veladura"></div>
		<div class="hero-texto largura">
			<span class="selo">{serie.origem}</span>
			<h1>{serie.titulo}</h1>
			<p style="max-width:560px">{sinopseSerie(serie)}</p>
			<p class="legenda-suave">{feitos.length} de {serie.episodios.length} episódios · ordem {serie.ordem}</p>
			<p style="display:flex;gap:12px;flex-wrap:wrap">
				{#if pendente}
					<a class="botao-solido" href="#/episodio/{pendente}">
						{feitos.length > 0 ? 'Continuar' : 'Começar'} · {serie.episodios.find((e) => e.id === pendente)?.titulo}
					</a>
				{:else}
					<a class="botao-marfim" href="#/episodio/{serie.episodios[serie.episodios.length - 1].id}">Rever último episódio</a>
				{/if}
			</p>
			{#if rascunho && pendente}
				<p class="legenda-suave" style="margin:0">
					Você parou na etapa {etiquetasEtapa[rascunho.etapa] ?? rascunho.etapa} deste episódio; o rascunho de resposta está guardado.
				</p>
			{/if}
		</div>
	</section>

	<section class="largura" style="padding:30px 0 56px" aria-labelledby="t-lista">
		<h2 id="t-lista" class="secao-titulo">Episódios</h2>
		<ol style="list-style:none;padding:0;margin:16px 0 0">
			{#each serie.episodios as episodio, indice (episodio.id)}
				{@const situacao = estadoEpisodio(episodio.id)}
				<li class="lista-linha" style="gap:18px">
					<span aria-hidden="true" style="font-size:22px;width:34px;text-align:center;color:var(--ambar)">{indice + 1}</span>
					<span class="miniatura"><Foto src={serie.capa} alt="" /></span>
					<div style="flex:1">
						<strong>{episodio.titulo}</strong>
						<p class="legenda-suave" style="margin:2px 0 0">{episodio.minutos} min · {situacao.rotulo}</p>
					</div>
					{#if situacao.liberado}
						<a class="botao-solido" href="#/episodio/{episodio.id}">
						{feitos.includes(episodio.id) ? 'Rever' : temRoteiro(episodio.id) ? 'Praticar' : 'Ver ficha'}
						</a>
					{:else}
						<span class="chave legenda-suave" role="img" aria-label="Episódio bloqueado">🔒</span>
					{/if}
				</li>
			{/each}
		</ol>
	</section>
{/if}
