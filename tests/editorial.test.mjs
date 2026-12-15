import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import ts from 'typescript';

const source = readFileSync(new URL('../src/lib/config/editorial.ts', import.meta.url), 'utf8');

async function carregar(configuracao) {
	const { outputText } = ts.transpileModule(configuracao, {
		compilerOptions: { module: ts.ModuleKind.ESNext }
	});
	return (await import(`data:text/javascript;base64,${Buffer.from(outputText).toString('base64')}`)).editorial;
}

test('Tema e Prática com concordância e chamadas padrão', async () => {
	const { mensagens, rotulos } = await carregar(source);
	assert.equal(mensagens.praticas(1), '1 prática');
	assert.equal(mensagens.praticas(2), '2 práticas');
	assert.equal(mensagens.progresso(1, 1), '1 de 1 prática concluída');
	assert.equal(mensagens.progresso(2, 5), '2 de 5 práticas concluídas');
	assert.equal(mensagens.disponiveis(1), '1 tema disponível');
	assert.equal(mensagens.disponiveis(3), '3 temas disponíveis');
	assert.equal(mensagens.posicao(3, 5), 'Prática 3 de 5');
	assert.equal(rotulos.voltarTema, 'Voltar ao tema');
});

test('Módulo e Exercício com flexão no masculino', async () => {
	const alternativo = source
		.replace("singular: 'tema', plural: 'temas'", "singular: 'módulo', plural: 'módulos'")
		.replace("singular: 'prática', plural: 'práticas', genero: 'f'", "singular: 'exercício', plural: 'exercícios', genero: 'm'");
	const { mensagens, rotulos, textos } = await carregar(alternativo);
	assert.equal(mensagens.progresso(1, 1), '1 de 1 exercício concluído');
	assert.equal(mensagens.progresso(2, 5), '2 de 5 exercícios concluídos');
	assert.equal(mensagens.disponiveis(3), '3 módulos disponíveis');
	assert.equal(rotulos.proxima, 'Próximo exercício');
	assert.equal(rotulos.etapas, 'Etapas do exercício');
	assert.equal(textos.semTemas, 'Nenhum módulo disponível no momento');
});
