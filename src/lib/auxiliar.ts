import { roteiros, series, type Perfil, type Serie } from './types';

/** Categoria derivada do identificador: a,p atendimento; l,d liderança; demais comunicação. */
export function categoriaSerie(s: Serie): string {
	if (s.id === 'a' || s.id === 'p') return 'Atendimento';
	if (s.id === 'l' || s.id === 'd') return 'Liderança';
	return 'Comunicação';
}

const sinopsesSerie: Record<string, string> = {
	a: 'Transformar reclamações em conversas que recuperam a confiança do cliente.',
	l: 'Ajustar a comunicação da equipe à nova responsabilidade de liderar.',
	c: 'Preparar e conduzir conversas de alto risco com clareza e respeito.',
	s: 'Dizer o que precisa ser dito sem atacar nem ceder demais.',
	n: 'Conversar sobre prazos com dados, alternativas e acordos claros.',
	d: 'Transferir tarefas mantendo objetivo, autonomia e acompanhamento.',
	p: 'Aplicar o protocolo da empresa nas situações do dia a dia do atendimento.',
	e: 'Acolher preocupações das pessoas sem perder o foco do trabalho.'
};

const sinopsesEpisodio: Record<string, string> = {
	a1: 'Atender uma reclamação com procedimento simples e sem prometer além da conta.',
	a2: 'Praticar a escuta ativa em uma ligação tensa de cobrança indevida.',
	a4: 'Explicar limites do que a empresa pode fazer sem desqualificar o pedido.',
	a5: 'Retomar o contato depois de um erro e reconstruir a relação.',
	l1: 'Mapear a equipe e abrir conversas de trabalho com cada pessoa.',
	l3: 'Negociar prioridades quando tudo parece urgente.',
	l4: 'Sugerir um caminho sem assumir o controle do trabalho alheio.',
	l5: 'Nomear avanços concretos no lugar de elogios vagos.',
	c2: 'Sustentar a conversa quando a outra pessoa discorda da sua leitura.',
	c3: 'Recusar um pedido mantendo a relação de trabalho.',
	c4: 'Reduzir a temperatura de uma conversa acalorada.',
	c5: 'Transformar um desacordo em um acordo verificável.',
	c6: 'Retomar uma conversa que terminou mal.',
	p1: 'Consultar o protocolo antes de responder ao cliente.',
	p2: 'Encaminhar casos que não são da sua alçada.',
	e1: 'Ouvir uma preocupação pessoal em contexto de trabalho.',
	e2: 'Validar a perspectiva do outro sem concordar por obrigação.'
};

export function sinopseSerie(s: Serie): string {
	return sinopsesSerie[s.id] ?? s.titulo;
}

export function sinopseEpisodio(id: string): string {
	return sinopsesEpisodio[id] ?? 'Ficha descritiva do P0.';
}

export type EstadoEditorial = 'available' | 'preview' | 'coming_soon';

export function estadoEditorial(id: string): EstadoEditorial {
	return Object.hasOwn(roteiros, id) ? 'available' : 'preview';
}

export function temRoteiro(id: string): boolean {
	return estadoEditorial(id) === 'available';
}

export function seriePorId(id: string): Serie | undefined {
	return series.find((s) => s.id === id);
}

export function episodioPorId(id: string): { serie: Serie; episodio: { id: string; titulo: string; minutos: number } } | null {
	for (const serie of series) {
		const episodio = serie.episodios.find((e) => e.id === id);
		if (episodio) return { serie, episodio };
	}
	return null;
}

/** Recência fictícia (dias atrás) das sementes, por perfil e série. */
export const recencia: Record<Perfil, Record<string, number>> = {
	Marina: { a: 0, c: 1, s: 3, n: 5 },
	Rafael: { l: 0, c: 2, s: 3, d: 6 },
	Patrícia: {}
};

export function rotuloRelativo(quando: number, agora = Date.now()): string {
	const dias = Math.floor((agora - quando) / 86400000);
	if (dias <= 0) return 'Hoje';
	if (dias === 1) return 'Ontem';
	if (dias < 7) return `${dias} dias atrás`;
	return new Date(quando).toLocaleDateString('pt-BR');
}
