import { recencia, temRoteiro } from './auxiliar';
import { indicadores, perfis, series, type Perfil, type Progresso, type Tentativa } from './types';

export type Grupo = 'Atendimento' | 'Liderança' | 'Administração';

export const grupos: Grupo[] = ['Atendimento', 'Liderança', 'Administração'];

export const grupoDoPerfil: Record<Perfil, Grupo> = {
	Marina: 'Atendimento',
	Rafael: 'Liderança',
	'Patrícia': 'Administração'
};

export const perfilPadrao: Perfil = 'Marina';

function agora(): number {
	return Date.now();
}

/** Sementes de progresso a partir de dados.json (concluidos), incluindo histórico de tentativas. */
function sementesProgresso(perfil: Perfil): Progresso {
	const p: Progresso = { serieConcluidos: {}, tentativas: {}, rascunho: {}, minutos: {} };
	for (const serie of series) {
		const n = serie.concluidos[perfil];
		if (n === undefined) continue;
		p.serieConcluidos[serie.id] = serie.episodios.slice(0, n).map((e) => e.id);
		for (const e of serie.episodios.slice(0, n)) p.minutos[e.id] = e.minutos;
	}
	p.tentativas = sementesTentativas(perfil);
	return p;
}

/** Sementes de tentativas de demonstração (histórico de Marina, escuta ativa em a2). */
function sementesTentativas(perfil: Perfil): Record<string, Tentativa[]> {
	if (perfil !== 'Marina') return {};
	const t = agora();
	return {
		a2: [
			{
				texto: 'Vou consultar seu cadastro.',
				quando: t - 6 * 3600000,
				orientacao: 'Você respondeu pelo procedimento, sem retomar o que a cliente contou.',
				trecho: 'Vou consultar seu cadastro.'
			},
			{
				texto: 'Antes de consultar seu cadastro, pode me contar o que aconteceu?',
				quando: t - 3600000,
				orientacao: 'Você retomou o que a cliente contou antes de responder.',
				trecho: 'Antes de consultar seu cadastro, pode me contar o que aconteceu?'
			}
		]
	};
}

/** Disponibilidade por grupo, semeada de concluidos: presente = liberada. */
function sementesDisponibilidade(): Record<string, Record<Grupo, boolean>> {
	const d: Record<string, Record<Grupo, boolean>> = {};
	for (const serie of series) {
		d[serie.id] = { Atendimento: false, Liderança: false, Administração: false };
		for (const perfil of Object.keys(serie.concluidos) as Perfil[]) {
			d[serie.id][grupoDoPerfil[perfil]] = true;
		}
	}
	return d;
}

const CHAVE = 'entrevozes:p0';
const chavePerfil = (p: Perfil) => `${CHAVE}:progresso:${p}`;
const CHAVE_ADMIN = `${CHAVE}:disponibilidade`;

function lerJSON<T>(chave: string): T | null {
	try {
		const bruto = localStorage.getItem(chave);
		return bruto ? (JSON.parse(bruto) as T) : null;
	} catch {
		return null;
	}
}

function escreverJSON(chave: string, valor: unknown): void {
	try {
		localStorage.setItem(chave, JSON.stringify(valor));
	} catch {
		/* armazenamento indisponível: segue em memória */
	}
}

export const estado = $state({
	perfil: perfilPadrao as Perfil,
	progresso: {
		Marina: sementesProgresso('Marina'),
		Rafael: sementesProgresso('Rafael'),
		'Patrícia': sementesProgresso('Patrícia')
	} as Record<Perfil, Progresso>,
	disponibilidade: sementesDisponibilidade(),
	menuAberto: false,
	busca: '',
	categoria: null as string | null
});

function carregar(): void {
	if (typeof window === 'undefined') return;
	const hashPerfil = new URLSearchParams((location.hash.split('?')[1] ?? '')).get('perfil');
	const salvo = (hashPerfil ?? localStorage.getItem(`${CHAVE}:perfil`)) as Perfil | null;
	if (salvo && salvo in perfis) estado.perfil = salvo;
	for (const p of Object.keys(perfis) as Perfil[]) {
		const dados = lerJSON<Progresso>(chavePerfil(p));
		if (dados) estado.progresso[p] = { ...sementesProgresso(p), ...dados };
	}
	const admin = lerJSON<Record<string, Record<Grupo, boolean>>>(CHAVE_ADMIN);
	if (admin) estado.disponibilidade = admin;
}

function persistir(): void {
	if (typeof window === 'undefined') return;
	escreverJSON(chavePerfil(estado.perfil), estado.progresso[estado.perfil]);
	escreverJSON(CHAVE_ADMIN, estado.disponibilidade);
	localStorage.setItem(`${CHAVE}:perfil`, estado.perfil);
}

carregar();

export function trocarPerfil(p: Perfil): void {
	estado.perfil = p;
	estado.busca = '';
	estado.categoria = null;
	estado.menuAberto = false;
	persistir();
	navegar(p === 'Patrícia' ? '/administracao' : '/inicio');
}

export function restaurar(): void {
	for (const p of Object.keys(perfis) as Perfil[]) localStorage.removeItem(chavePerfil(p));
	localStorage.removeItem(CHAVE_ADMIN);
	estado.progresso = {
		Marina: sementesProgresso('Marina'),
		Rafael: sementesProgresso('Rafael'),
		'Patrícia': sementesProgresso('Patrícia')
	};
	estado.disponibilidade = sementesDisponibilidade();
	persistir();
}

export function navegar(caminho: string): void {
	if (typeof window === 'undefined') return;
	const destino = `#${caminho}`;
	if (location.hash !== destino) location.hash = destino;
	else window.dispatchEvent(new HashChangeEvent('hashchange'));
}

export function progresso(): Progresso {
	return estado.progresso[estado.perfil];
}

export function serieLiberada(serieId: string, perfil: Perfil = estado.perfil): boolean {
	return estado.disponibilidade[serieId]?.[grupoDoPerfil[perfil]] === true;
}

export function seriesDisponiveis(perfil: Perfil = estado.perfil): typeof series {
	return series.filter((s) => serieLiberada(s.id, perfil));
}

export function concluidosNaSerie(serieId: string): string[] {
	return progresso().serieConcluidos[serieId] ?? [];
}

export function pendenteNaSerie(serieId: string): string | null {
	const serie = series.find((s) => s.id === serieId);
	if (!serie) return null;
	const feitos = new Set(concluidosNaSerie(serieId));
	return serie.episodios.find((e) => !feitos.has(e.id))?.id ?? null;
}

export function episodioLiberado(serieId: string, episodioId: string): boolean {
	const serie = series.find((s) => s.id === serieId);
	if (!serie) return false;
	if (serie.ordem !== 'sequencial') return true;
	const pendente = pendenteNaSerie(serieId);
	return concluidosNaSerie(serieId).includes(episodioId) || episodioId === pendente;
}

export function salvarRascunho(episodioId: string, etapa: string, texto: string): void {
	const p = progresso();
	p.rascunho[episodioId] = { etapa, texto };
	persistir();
}

export function registrarTentativa(episodioId: string, tentativa: Tentativa): void {
	const p = progresso();
	p.tentativas[episodioId] = [...(p.tentativas[episodioId] ?? []), tentativa];
	persistir();
}

export function concluirEpisodio(serieId: string, episodioId: string, minutosConteudo: number): void {
	const p = progresso();
	if (!p.serieConcluidos[serieId]) p.serieConcluidos[serieId] = [];
	if (!p.serieConcluidos[serieId].includes(episodioId)) {
		p.serieConcluidos[serieId].push(episodioId);
		p.minutos[episodioId] = minutosConteudo;
	}
	delete p.rascunho[episodioId];
	if (p.iniciadas) delete p.iniciadas[episodioId];
	persistir();
}

export function alternarDisponibilidade(serieId: string, grupo: Grupo): void {
	const d = estado.disponibilidade[serieId];
	if (d) d[grupo] = !d[grupo];
	persistir();
}

export function indicadoresDe(grupo: Grupo): [number, number, number] | null {
	return indicadores[grupo] ?? null;
}

export function iniciarEpisodio(episodioId: string): void {
	const p = progresso();
	if (p.iniciadas?.[episodioId]) return;
	p.iniciadas = { ...p.iniciadas, [episodioId]: true };
	persistir();
}

export function roteirosLiberados(serieId: string) {
	const serie = series.find((s) => s.id === serieId);
	return serieLiberada(serieId)
		? serie?.episodios.filter((e) => temRoteiro(e.id) && episodioLiberado(serieId, e.id)) ?? []
		: [];
}

export function seriesEmAndamento() {
	const p = progresso();
	const ordem = recencia[estado.perfil];
	function ultimaTentativa(serie: (typeof series)[number]): number {
		return Math.max(0, ...serie.episodios.filter((e) => temRoteiro(e.id)).flatMap((e) => (p.tentativas[e.id] ?? []).map((t) => t.quando)));
	}
	return seriesDisponiveis().filter((serie) => {
		const feitos = concluidosNaSerie(serie.id);
		return (feitos.length > 0 && feitos.length < serie.episodios.length)
			|| roteirosLiberados(serie.id).some((e) => p.rascunho[e.id] || p.iniciadas?.[e.id]
				|| (!feitos.includes(e.id) && p.tentativas[e.id]?.length));
	}).sort((a, b) =>
		ultimaTentativa(b) - ultimaTentativa(a) || (ordem[a.id] ?? 99) - (ordem[b.id] ?? 99)
	);
}

export function destinoNaSerie(serieId: string): string | null {
	const roteiros = roteirosLiberados(serieId);
	const feitos = concluidosNaSerie(serieId);
	const p = progresso();
	return roteiros.find((e) => p.rascunho[e.id])?.id
		?? roteiros.find((e) => !feitos.includes(e.id))?.id
		?? roteiros[0]?.id
		?? null;
}
