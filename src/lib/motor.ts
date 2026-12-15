import type { Roteiro } from './types';

const NEGACOES = ['nao', 'nunca', 'jamais', 'nenhum', 'nada'];

export function normalizar(texto: string): string {
	return texto
		.normalize('NFD')
		.replace(/[\u0300-\u036f]/g, '')
		.toLowerCase()
		.replace(/\s+/g, ' ')
		.trim();
}

function posNegada(texto: string, indice: number): boolean {
	const janela = texto.slice(Math.max(0, indice - 24), indice);
	return NEGACOES.some((n) => {
		const pos = janela.lastIndexOf(` ${n} `);
		if (pos >= 0) return true;
		return janela.trim().startsWith(n);
	});
}

function grupoCorresponde(grupo: [string[], string], texto: string): string | null {
	for (const expressao of grupo[0]) {
		const alvo = normalizar(expressao);
		let indice = texto.indexOf(alvo);
		while (indice !== -1) {
			if (!posNegada(texto, indice)) return alvo;
			indice = texto.indexOf(alvo, indice + 1);
		}
	}
	return null;
}

export interface Avaliacao {
	correspondencias: [string | null, string | null];
	orientacoes: string[];
	proximo: string;
	trecho: string;
}

/** Motor de devolutiva: simulação por regras, sem inferir emoção ou competência. */
export function avaliar(roteiro: Roteiro, resposta: string): Avaliacao {
	const texto = normalizar(resposta);
	const m1 = roteiro.grupos[0] ? grupoCorresponde(roteiro.grupos[0], texto) : null;
	const m2 = roteiro.grupos[1] ? grupoCorresponde(roteiro.grupos[1], texto) : null;
	const correspondencias: [string | null, string | null] = [m1, m2];

	let orientacoes: string[] = [];
	let proximo = roteiro.neutra;
	if (m1 && m2) {
		orientacoes = [roteiro.grupos[0][1], roteiro.grupos[1][1]];
		proximo = roteiro.proximos[2];
	} else if (m1) {
		orientacoes = [roteiro.grupos[0][1]];
		proximo = roteiro.proximos[0];
	} else if (m2) {
		orientacoes = [roteiro.grupos[1][1]];
		proximo = roteiro.proximos[1];
	}

	const achado = m1 ?? m2;
	const trecho = achado ? fraseCom(resposta, achado) : primeiraFrase(resposta);
	return { correspondencias, orientacoes, proximo, trecho };
}

function primeiraFrase(texto: string): string {
	const frases = texto.split(/(?<=[.!?])\s+/).filter((f) => f.trim().length > 0);
	return (frases[0] ?? texto).trim();
}

function fraseCom(texto: string, alvo: string): string {
	for (const frase of texto.split(/(?<=[.!?])\s+/)) {
		if (normalizar(frase).includes(alvo)) return frase.trim();
	}
	return primeiraFrase(texto);
}
