import dados from '../data/produtos.json';

export type Categoria = 'duas-pecas' | 'peca-unica' | 'adjuvantes';

export interface Produto {
  id: string;
  categoria: Categoria;
  nome: string;
  tipo: string;
  indicacoes: string[];
  caracteristicas: string[];
  tamanho: string | null;
  recorte: string | null;
  marca: string;
  referencia: string;
  tasy: string;
  kit: { placa?: string | null; bolsaIntestinal?: string | null; bolsaUrinaria?: string | null } | null;
  imagens: string[];
  componente: 'placa' | 'bolsa' | 'peca-unica' | 'adjuvante';
  base: 'plana' | 'convexa' | 'concava' | null;
  efluente: ('intestinal' | 'urinaria')[];
  flange: number | null;
}

export const produtos = dados as Produto[];

export const INSTITUICAO = {
  sigla: 'HAOC',
  nome: 'Hospital Alemão Oswaldo Cruz',
  atualizacao: 'novembro de 2026',
};

export const AUTORA = {
  nome: 'Nicole Silva Farias',
  linkedin: 'https://www.linkedin.com/in/nicole-silva-farias-4066061b6',
  foto: '/nicole.jpg',
};

export const categorias: { id: Categoria; titulo: string; resumo: string }[] = [
  {
    id: 'duas-pecas',
    titulo: 'Equipamento de duas peças',
    resumo: 'Placa adesiva e bolsa separadas. Permite substituir a bolsa sem remover a placa adesiva da pele.',
  },
  {
    id: 'peca-unica',
    titulo: 'Equipamento de peça única',
    resumo: 'Bolsa e base adesiva integradas. Para troca, é necessária a remoção de todo o dispositivo.',
  },
  {
    id: 'adjuvantes',
    titulo: 'Adjuvantes',
    resumo: 'Pós, pastas, anéis, filtros, cinto e protetor cutâneo que complementam o equipamento coletor.',
  },
];

export const tituloCategoria = (c: Categoria) => categorias.find((x) => x.id === c)!.titulo;

const digitos = (s: string | null | undefined) => (s ?? '').replace(/\D/g, '');

export const porTasy = (codigo: string | null | undefined) =>
  digitos(codigo) ? produtos.find((p) => digitos(p.tasy) === digitos(codigo)) : undefined;

/** Itens que encaixam com o produto: bolsas da placa, ou placas da bolsa. */
export function compativeis(p: Produto): { rotulo: string; codigo: string; produto?: Produto }[] {
  if (p.kit) {
    const out = [];
    if (p.kit.bolsaIntestinal) out.push({ rotulo: 'Bolsa intestinal', codigo: p.kit.bolsaIntestinal });
    if (p.kit.bolsaUrinaria) out.push({ rotulo: 'Bolsa urinária', codigo: p.kit.bolsaUrinaria });
    return out.map((x) => ({ ...x, produto: porTasy(x.codigo) }));
  }
  if (p.componente === 'bolsa') {
    return produtos
      .filter((x) => x.kit && [x.kit.bolsaIntestinal, x.kit.bolsaUrinaria].some((c) => digitos(c) === digitos(p.tasy)))
      .map((x) => ({ rotulo: x.tipo, codigo: x.tasy, produto: x }));
  }
  return [];
}

const semAcento = (s: string) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

export const textoBusca = (p: Produto) =>
  semAcento(
    [p.nome, p.tipo, p.marca, p.referencia, p.tasy, p.tamanho, p.recorte, ...p.indicacoes, ...p.caracteristicas,
      p.kit ? Object.values(p.kit).join(' ') : ''].filter(Boolean).join(' '),
  );

export const rotuloBase = { plana: 'Plana', convexa: 'Convexa', concava: 'Côncava' } as const;
