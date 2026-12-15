type Conceito = 'serie' | 'episodio';
type Termo = { singular: string; plural: string; genero: 'm' | 'f' };

const locale = 'pt-BR';
const termos = {
	serie: { singular: 'tema', plural: 'temas', genero: 'm' },
	episodio: { singular: 'prática', plural: 'práticas', genero: 'f' }
} satisfies Record<Conceito, Termo>;

const tema: Termo = termos.serie;
const pratica: Termo = termos.episodio;
const inicial = (texto: string) => texto[0].toLocaleUpperCase(locale) + texto.slice(1);
const feminino = (termo: Termo) => termo.genero === 'f';
const artigo = (termo: Termo) => feminino(termo) ? 'a' : 'o';
const participio = (radical: string, termo: Termo, plural = false) =>
	radical + artigo(termo) + (plural ? 's' : '');
const doTermo = (termo: Termo) => `d${artigo(termo)} ${termo.singular}`;
const nenhum = (termo: Termo) => feminino(termo) ? 'Nenhuma' : 'Nenhum';

export const editorial = {
	locale,
	termos,
	rotulos: {
		praticas: inicial(pratica.plural),
		iniciar: `Iniciar ${pratica.singular}`,
		continuar: `Continuar ${pratica.singular}`,
		proxima: `${participio('Próxim', pratica)} ${pratica.singular}`,
		repetir: 'Praticar novamente',
		concluir: `Concluir ${pratica.singular}`,
		concluida: `${inicial(pratica.singular)} ${participio('concluíd', pratica)}`,
		concluidas: `${inicial(pratica.plural)} ${participio('concluíd', pratica, true)}`,
		conhecer: `Conhecer ${tema.singular}`,
		voltarTema: `Voltar ${feminino(tema) ? 'à' : 'ao'} ${tema.singular}`,
		explorar: `Explorar ${tema.plural}`,
		outros: `Explore ${participio('outr', tema, true)} ${tema.plural}`,
		andamento: `${inicial(tema.plural)} em andamento`,
		continuidades: 'Continue praticando',
		lista: `Ver ${pratica.plural}`,
		verFicha: 'Ver ficha',
		buscar: `Buscar ${tema.singular} ou categoria`,
		etapas: `Etapas ${doTermo(pratica)}`,
		bloqueada: `${inicial(pratica.singular)} ${participio('bloquead', pratica)}`
	},
	textos: {
		semTemas: `${nenhum(tema)} ${tema.singular} disponível no momento`,
		semResultados: `${nenhum(tema)} ${tema.singular} corresponde`,
		semAndamento: `${nenhum(tema)} ${tema.singular} em andamento agora.`,
		temaAusente: `${inicial(tema.singular)} ${participio('não encontrad', tema)}`,
		praticaAusente: `${inicial(pratica.singular)} ${participio('não encontrad', pratica)}`,
		semAcesso: `${feminino(tema) ? 'Esta' : 'Este'} ${tema.singular} está indisponível para o seu grupo.`,
		prerequisito: `${inicial(tema.singular)} de ordem sequencial. Conclua as atividades anteriores para abrir ${artigo(pratica)} ${pratica.singular}.`,
		previa: `Prévia do P0. ${inicial(artigo(pratica))} ${pratica.singular} ainda não tem roteiro interativo. A ficha não registra conclusão.`,
		semTentativas: `Comece com ${feminino(pratica) ? 'uma' : 'um'} ${pratica.singular}`,
		convite: `Ao enviar uma resposta, a comparação entre tentativas aparece aqui.`
	},
	mensagens: {
		tema: (titulo: string) => `${inicial(tema.singular)} ${titulo}`,
		capa: (titulo: string) => `Capa ${doTermo(tema)} ${titulo}`,
		posicao: (posicao: number, total: number) => `${inicial(pratica.singular)} ${posicao} de ${total}`,
		progresso: (feitos: number, total: number) =>
			`${feitos} de ${total} ${total === 1 ? pratica.singular : pratica.plural} ${participio('concluíd', pratica, total !== 1)}`,
		praticas: (total: number) => `${total} ${total === 1 ? pratica.singular : pratica.plural}`,
		disponiveis: (total: number) => `${total} ${total === 1 ? tema.singular + ' disponível' : tema.plural + ' disponíveis'}`,
		personalizadas: (total: number) => `${total} ${total === 1 ? 'trilha personalizada' : 'trilhas personalizadas'}`,
		contabilizada: (minutos: number) => `${inicial(artigo(pratica))} ${pratica.singular} foi ${participio('contabilizad', pratica)} uma vez, com ${minutos} min de conteúdo estimado.`
	}
};
