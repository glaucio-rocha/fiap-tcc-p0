<script lang="ts">
	import { editorial } from '../config/editorial';
	import Foto from './Foto.svelte';
	import { categoriaSerie } from '../auxiliar';
	import { alternarDisponibilidade, estado, grupos, indicadoresDe, type Grupo } from '../estado.svelte';
	import { series } from '../types';

	let aba = $state<'visao' | 'catalogo' | 'grupos'>('visao');
	let grupoSelecionado = $state<Grupo>('Atendimento');

	const numeros = $derived(indicadoresDe(grupoSelecionado));

	function seriesDoGrupo(g: Grupo): number {
		return series.filter((s) => estado.disponibilidade[s.id]?.[g] === true).length;
	}

	function personalizadasDoGrupo(g: Grupo): number {
		return series.filter((s) => s.origem === 'Trilha personalizada' && estado.disponibilidade[s.id]?.[g] === true).length;
	}
	const { mensagens } = editorial;
</script>

<div class="admin">
	<section class="largura" style="padding:36px 3vw 56px">
		<h1 class="secao-titulo">Administração</h1>
		<p class="legenda-suave">
			Dados ilustrativos e agregados dos últimos 30 dias, separados dos perfis de demonstração. A
			administração não acessa tentativas, respostas individuais nem indicadores por pessoa.
		</p>

		<div class="abas" role="tablist" aria-label="Abas da administração">
			<button type="button" role="tab" aria-selected={aba === 'visao'} onclick={() => (aba = 'visao')}>
				Visão geral
			</button>
			<button type="button" role="tab" aria-selected={aba === 'catalogo'} onclick={() => (aba = 'catalogo')}>
				Catálogo
			</button>
			<button type="button" role="tab" aria-selected={aba === 'grupos'} onclick={() => (aba = 'grupos')}>
				Grupos
			</button>
		</div>

		{#if aba === 'visao'}
			<div role="tabpanel" aria-label="Visão geral">
				<div class="seletor">
					<label for="selecao-grupo">Grupo</label>
					<select id="selecao-grupo" bind:value={grupoSelecionado}>
						{#each grupos as g (g)}
							<option value={g}>{g}</option>
						{/each}
					</select>
				</div>

				<div style="display:grid;grid-template-columns:repeat(3,1fr);gap:16px">
					{#if numeros}
						<div class="caixa metrica">
							<span class="numero">{numeros[0]}</span>
							<p class="legenda-suave" style="margin:0">Pessoas ativas</p>
						</div>
						<div class="caixa metrica">
							<span class="numero">{numeros[1]}</span>
							<p class="legenda-suave" style="margin:0">Conclusões</p>
						</div>
						<div class="caixa metrica">
							<span class="numero">{numeros[2]}</span>
							<p class="legenda-suave" style="margin:0">Repetições</p>
						</div>
					{:else}
						<div class="caixa metrica" style="grid-column:1 / -1">
							<span class="numero">—</span>
							<p class="legenda-suave" style="margin:0">
								Sem dados ilustrativos para o grupo {grupoSelecionado} nesta demonstração.
							</p>
						</div>
					{/if}
				</div>
			</div>
		{:else if aba === 'catalogo'}
			<div role="tabpanel" aria-label="Catálogo">
				<p class="legenda-suave">
					Chaves de disponibilidade por grupo. As mudanças valem para os perfis ao trocar de menu.
				</p>

				{#each series as serie (serie.id)}
					<div class="lista-linha">
						<span class="miniatura"><Foto src={serie.capa} alt={mensagens.capa(serie.titulo)} /></span>
						<div style="flex:1">
							<strong>{serie.titulo}</strong>
							<p class="legenda-suave" style="margin:2px 0 0">
								{categoriaSerie(serie)} · {serie.origem} · {mensagens.praticas(serie.episodios.length)}
							</p>
						</div>
						<fieldset style="border:0;display:flex;gap:14px;margin:0;padding:0;flex-wrap:wrap">
							<legend class="legenda-suave" style="padding:0;margin-bottom:6px">Disponibilidade por grupo</legend>
							{#each grupos as g (g)}
								<label class="chave">
									<input
										type="checkbox"
										checked={estado.disponibilidade[serie.id]?.[g] === true}
										onchange={() => alternarDisponibilidade(serie.id, g)}
									/>
									{g}
								</label>
							{/each}
						</fieldset>
					</div>
				{/each}
			</div>
		{:else}
			<div role="tabpanel" aria-label="Grupos">
				<p class="legenda-suave">Somente nomes e totais — sem dados individuais.</p>
				{#each grupos as g (g)}
					<div class="caixa lista-linha" style="margin-bottom:12px">
						<div style="flex:1">
							<strong>{g}</strong>
							<p class="legenda-suave" style="margin:2px 0 0">
								{mensagens.disponiveis(seriesDoGrupo(g))} · {mensagens.personalizadas(personalizadasDoGrupo(g))}
							</p>
						</div>
					</div>
				{/each}
			</div>
		{/if}
	</section>
</div>
