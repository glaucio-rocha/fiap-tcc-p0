<script lang="ts">
	import { editorial } from '../lib/config/editorial';
	import '../app.css';
	import { estado, restaurar, trocarPerfil } from '../lib/estado.svelte';
	import { rota } from '../lib/rota.svelte';
	import type { Perfil } from '../lib/types';

	let { children } = $props();
	let confirmarRestauracao = $state(false);

	const nomes: Record<Perfil, string> = {
		Marina: 'Marina · Atendimento',
		Rafael: 'Rafael · Liderança',
		'Patrícia': 'Patrícia · Administração'
	};

	const perfisDemo: Perfil[] = ['Marina', 'Rafael', 'Patrícia'];

	function eAtual(prefixo: string): boolean {
		return rota.segmentos[0] === prefixo || (prefixo === 'inicio' && rota.segmentos.length === 0);
	}

	function irPara(caminho: string) {
		window.location.hash = caminho;
	}

	function aoDigitarBusca(evento: Event & { currentTarget: HTMLInputElement }) {
		estado.busca = evento.currentTarget.value;
		if (rota.segmentos[0] !== 'explorar') irPara('/explorar');
	}

	function aoRestaurar() {
		restaurar();
		confirmarRestauracao = false;
		estado.menuAberto = false;
		irPara('/inicio');
	}
	const { rotulos } = editorial;
</script>

<svelte:window
	onkeydown={(e) => {
		if (e.key === 'Escape' && estado.menuAberto) estado.menuAberto = false;
	}}
/>

<header class="barra">
	<a class="marca" href="#/inicio" aria-label="Entrevozes, página inicial">
		<svg width="34" height="30" viewBox="0 0 34 30" aria-hidden="true">
			<circle cx="12" cy="12" r="9" fill="none" stroke="#ffa860" stroke-width="2.4" />
			<path d="M7 20 L5 26 L12 21" fill="none" stroke="#ffa860" stroke-width="2.4" stroke-linejoin="round" />
			<circle cx="23" cy="17" r="8" fill="none" stroke="#fff4e6" stroke-width="2.4" />
			<path d="M27 24 L29 29 L22 25" fill="none" stroke="#fff4e6" stroke-width="2.4" stroke-linejoin="round" />
		</svg>
		Entrevozes
	</a>

	{#if estado.perfil !== 'Patrícia'}
		<nav class="navegacao" aria-label="Navegação principal">
			<a href="#/inicio" aria-current={eAtual('inicio') ? 'page' : undefined}>Início</a>
			<a href="#/explorar" aria-current={eAtual('explorar') ? 'page' : undefined}>Explorar</a>
			<a href="#/jornada" aria-current={eAtual('jornada') ? 'page' : undefined}>Minha jornada</a>
		</nav>
	{/if}

	<div class="barra-acao">
		{#if estado.perfil !== 'Patrícia'}
			<input
				id="busca-global"
				class="campo-busca"
				type="search"
				placeholder={rotulos.buscar}
				aria-label={rotulos.buscar}
				value={estado.busca}
				oninput={aoDigitarBusca}
			/>
		{/if}

		<div class="menu-perfil">
			<button
				type="button"
				class="menu-bota"
				aria-expanded={estado.menuAberto}
				aria-haspopup="menu"
				onclick={() => (estado.menuAberto = !estado.menuAberto)}
			>
				{nomes[estado.perfil]}
				<svg width="14" height="9" viewBox="0 0 14 9" aria-hidden="true">
					<path d="M1 1l6 6 6-6" fill="none" stroke="currentColor" stroke-width="2" />
				</svg>
			</button>
			{#if estado.menuAberto}
				<button
					type="button"
					class="fechar-fundo"
					aria-label="Fechar menu de perfil"
					onclick={() => (estado.menuAberto = false)}
				></button>
				<div class="menu-lista" role="menu">
					<p class="grupo-titulo">Demonstração</p>
					{#each perfisDemo as p (p)}
						<button type="button" role="menuitemradio" aria-checked={estado.perfil === p} onclick={() => trocarPerfil(p)}>
							{nomes[p]}
						</button>
					{/each}
					<p class="grupo-titulo">Exemplos fictícios · isolamento visual, não há segurança real</p>
					<button type="button" role="menuitem" onclick={() => (confirmarRestauracao = true)}>
						Restaurar demonstração
					</button>
					{#if confirmarRestauracao}
						<button type="button" class="botao-solido" role="menuitem" onclick={aoRestaurar}>
							Confirmar restauração
						</button>
					{/if}
				</div>
			{/if}
		</div>
	</div>
</header>

<main class="conteudo">
	{@render children()}
</main>
