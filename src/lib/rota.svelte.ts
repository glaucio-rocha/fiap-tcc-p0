export interface Rota {
	segmentos: string[];
	caminho: string;
}

function analisar(): Rota {
	if (typeof window === 'undefined') return { segmentos: ['inicio'], caminho: '/inicio' };
	const bruto = window.location.hash.replace(/^#\/?/, '').split('?')[0];
	const segmentos = bruto.split('/').filter(Boolean);
	if (segmentos.length === 0) return { segmentos: ['inicio'], caminho: '/inicio' };
	return { segmentos, caminho: `/${segmentos.join('/')}` };
}

export const rota = $state<Rota & { chave: number }>({ ...analisar(), chave: 0 });

if (typeof window !== 'undefined') {
	window.addEventListener('hashchange', () => {
		const nova = analisar();
		rota.segmentos = nova.segmentos;
		rota.caminho = nova.caminho;
		rota.chave = rota.chave + 1;
	});
}

export function irPara(caminho: string): void {
	window.location.hash = caminho;
}
