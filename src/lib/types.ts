import dados from './dados.json';

export type Perfil = 'Marina' | 'Rafael' | 'Patrícia';

export interface Episodio {
	id: string;
	titulo: string;
	minutos: number;
}

export interface Serie {
	id: string;
	titulo: string;
	capa: string;
	origem: string;
	ordem: 'recomendada' | 'sequencial';
	concluidos: Record<string, number>;
	episodios: Episodio[];
}

export type Etapa = 'Apresentacao' | 'Cena' | 'Resposta' | 'Devolutiva' | 'Fechamento';

export interface VideoEtapa {
	src: string;
	legendas: string;
	transcricao: string;
}

export interface Roteiro {
	midia?: Partial<Record<Etapa, VideoEtapa>>;
	competencia: string;
	intro: string;
	foto: string;
	cena: string;
	pergunta: string;
	exemplo: string;
	grupos: [string[], string][];
	proximos: string[];
	neutra: string;
	fim: string;
}

export interface Tentativa {
	texto: string;
	quando: number;
	orientacao: string;
	trecho: string;
}

export interface Progresso {
	serieConcluidos: Record<string, string[]>;
	tentativas: Record<string, Tentativa[]>;
	iniciadas?: Record<string, true>;
	rascunho: Record<string, { etapa: string; texto: string }>;
	minutos: Record<string, number>;
}

export type Roteiros = Record<string, Roteiro>;

export const perfis = dados.perfis as Record<Perfil, string[]>;
export const series = dados.series as unknown as Serie[];
export const roteiros = dados.roteiros as unknown as Roteiros;
export const indicadores = dados.indicadores_ativos_conclusoes_repeticoes as unknown as Record<
	string,
	[number, number, number]
>;

export function perfilPorId(id: string): Perfil | null {
	return (id === 'Marina' || id === 'Rafael' || id === 'Patrícia' ? id : null) as Perfil | null;
}
