const mentora = { src: '/fotos/mentora.png', alt: 'Fotografia da mentora' };

export const fotosMentora = {
	Apresentacao: mentora,
	Resposta: mentora,
	Devolutiva: mentora,
	Fechamento: mentora
};

export function fotoInterlocutor(src: string) {
	const papeis: Record<string, string> = {
		'/fotos/cliente.png': 'Fotografia da cliente',
		'/fotos/colaboradora.png': 'Fotografia da colaboradora'
	};
	return { src, alt: papeis[src] ?? 'Fotografia do interlocutor na cena' };
}
