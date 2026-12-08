# Buraco negro ASCII

O perfil usa `assets/black-hole-color.svg`, gerado por `scripts/generate_black_hole.py`
com a biblioteca padrão do Python. No README, somente a imagem inicial foi
substituída; o GIF original continua no repositório. A imagem mede 480 × 300 e
é apresentada com 320 × 200 pixels, alinhada à direita.
A forma original é preservada, com tinta de alto contraste, caracteres em
negrito mais pesado, tamanho ampliado e opacidade quase total. A textura
também tem mais células preenchidas para reforçar a visibilidade.

## Regenerar

Na raiz do repositório:

```bash
python3 scripts/generate_black_hole.py
```

Exemplo com todas as opções visuais:

```bash
python3 scripts/generate_black_hole.py \
  --width 480 --height 300 --particles 28 --speed 1 \
  --inclination 76 --density 84 --duration 24 \
  --light '#000000' --dark '#ffffff' --seed 2077
```

`--density` define o número de colunas; mais colunas produzem caracteres menores
e arquivos maiores. `--particles` controla os pontos móveis adicionais, não as
células da textura. `--inclination` vai de 0° (disco frontal) a 85°.
`--duration` é o ciclo global em segundos. `--speed` ajusta as velocidades antes
da quantização em voltas inteiras: pequenas alterações podem dar o mesmo resultado.
`--light` e `--dark` são as cores da tinta nos respectivos temas; use tons de
cinza para o anel central. O disco usa as paletas quentes descritas abaixo. A semente fixa torna a saída
reproduzível. `--output caminho.svg` permite gerar outra versão sem alterar a padrão.

## Matemática e movimento

A projeção do disco usa `x = r cos(θ)` e `y = r sin(θ) cos(i)`, seguida de uma
rotação de −13° na tela. Um campo de intensidade combina uma faixa elíptica,
estrias radiais senoidais, um anel estreito e dois arcos com intensidades
diferentes. Os arcos sugerem a imagem do disco curvada acima e abaixo da sombra.
Uma região circular é removida por recorte par/ímpar: não há círculo preto nem
retângulo de fundo, preservando a transparência inclusive no centro.

O brilho é convertido em caracteres `.,:;=+*#@`, ocupação de células e opacidade.
Uma onda CSS de opacidade, defasada pelo ângulo orbital, faz a luminosidade
percorrer a textura, com variação de 65% a 100%. Parte dos caracteres do disco
agora percorre órbitas elípticas via SMIL, além das partículas adicionais.
O anel e os arcos mantêm a silhueta. As elipses usam 8 segmentos cúbicos de Hermite,
com posição e tangente coincidentes na junção final. As velocidades relativas
seguem uma aproximação proporcional a `r^(-3/2)`, arredondada para um número
inteiro de voltas por ciclo global. Isso fecha as órbitas e as ondas no mesmo ciclo.

**É uma interpretação artística geométrica**, não uma simulação relativística.
Não há integração de geodésicas, redshift ou cálculo físico de emissão/Doppler.
O centro vazio representa visualmente a sombra aparente do buraco negro; não
mede o horizonte de eventos. O recorte oculta partículas ao passarem pela sombra.

## Referência e créditos

Referência visual principal: [Astro ASCII, de Kenny (kenny2077)](https://github.com/kenny2077/astro-ascii),
particularmente [o código do buraco negro](https://github.com/kenny2077/astro-ascii/blob/main/art/black-hole/index.html).
O código consultado é publicado sob [MIT](https://github.com/kenny2077/astro-ascii/blob/main/LICENSE),
Copyright (c) 2026 Kenny (kenny2077). Ele usa Canvas, caracteres Unicode de
pontos, dithering Bayer e traçado de raios Schwarzschild por RK4, com origem
metodológica creditada a bas3line/ascii. Sua textura de gás gira em ciclos fechados.

Este gerador tem implementação independente: não copia código, texturas,
fotografias ou arquivos da referência. Adapta a direção visual para ASCII
imprimível, cores quentes, transparência e SVG compacto. Não reproduz fielmente o
traçado relativístico nem a paleta colorida da referência. Os créditos também
estão nos metadados do SVG, sem acrescentar texto visível ao perfil.

## Compatibilidade e representação estática

O SVG é carregado como `<img>`; não há JavaScript, fontes remotas, dependências
Python externas ou serviços adicionais. CSS e SMIL ficam dentro da imagem.
Os atributos estáticos desenham uma composição completa quando animações não
são executadas. Com `prefers-reduced-motion: reduce`, a textura fica imóvel e
as partículas animadas são escondidas e os caracteres móveis são substituídos
por cópias estáticas, mantendo o disco completo.

A cor é escolhida por `prefers-color-scheme` dentro do SVG. Isso depende do
esquema informado pelo navegador/elemento pai; configurações que forçam um tema
sem comunicar o esquema podem selecionar a tinta errada. Não se deve assumir
que SVG herda a cor do texto do README.

A [MDN documenta as restrições de SVG como imagem](https://developer.mozilla.org/en-US/docs/Web/SVG/Guides/SVG_as_an_image)
e [animações SMIL](https://developer.mozilla.org/en-US/docs/Web/SVG/Guides/SVG_animation_with_SMIL).
O [GitHub documenta imagens SVG](https://docs.github.com/en/repositories/working-with-files/using-files/working-with-non-code-files),
mas avisa que seu visualizador de arquivos não suporta animação embutida.
Portanto, suporte do navegador não constitui garantia do visualizador ou do
README publicado. Sanitização, cache e políticas do GitHub podem afetar o
resultado. Sem commit/push, o perfil remoto continua exibindo o GIF antigo.

## Validação desta entrega

- XML analisado por `xml.etree.ElementTree`.
- Geração reproduzível, argumentos inválidos e preservação do texto do README verificados.
- Curvas fechadas e tangentes de junção verificadas numericamente.
- Renderização estática verificada com librsvg nos dois tons de tinta sobre fundos claro/escuro.
- Transparência e ausência de scripts/recursos externos verificadas.
- SVG padrão: aproximadamente 165 KB; o tamanho exato aparece ao regenerar.
- Firefox disponível no ambiente encerrou com código 139 no modo headless;
  Chromium e Playwright não estão disponíveis para uma validação automatizada.
  Fluidez em navegador e renderização como `<img>` no GitHub **ainda não foram confirmadas**.

Para finalizar a revisão visual, abra o SVG como imagem em um HTML local no
Firefox e Chromium, nos dois temas. Observe pelo menos um ciclo de 24 segundos,
a passagem pela sombra, o fechamento do movimento e a preferência de movimento
reduzido. Após publicação autorizada, confira o README no próprio GitHub.

## Correção de movimento

A versão anterior mantinha o disco imóvel e variava o brilho em apenas 5%,
tornando a rotação pouco perceptível. A nova saída anima 244 caracteres do disco
e 28 partículas. O arquivo publicado foi inspecionado e continha CSS e SMIL;
a revisão nova foi validada estruturalmente, mas ainda precisa ser publicada e
conferida como imagem no perfil. Não foi realizado commit ou push automático.

## Cor sem alteração da forma

A saída atual é `assets/black-hole-color.svg`. O SVG monocromático anterior é
preservado em `assets/black-hole.svg`. O README usa o novo nome para evitar
reutilizar o endereço da versão antiga em cache; dimensões e alinhamento são iguais.

A referência cromática é a [visualização de buraco negro da NASA](https://science.nasa.gov/universe/black-hole-week/):
cobre nas regiões tênues, laranja no disco e dourado claro nas mais brilhantes.
O anel mais interno conserva preto/branco conforme o tema, e o centro continua
transparente. Essas cores são artísticas, não uma medição de temperatura ou
simulação de emissão. Nenhuma fotografia foi incorporada.

As opções `--palette-light` e `--palette-dark` aceitam três cores hexadecimais
separadas por vírgulas, na ordem cobre, laranja e destaque:

```bash
python3 scripts/generate_black_hole.py \
  --palette-light '#a13e1a,#bf650e,#856014' \
  --palette-dark '#c95726,#ff9f43,#ffe4b5'
```

A revisão compara o XML antigo e o novo removendo somente estilos e classes
de cor: geometria, caracteres, coordenadas, opacidades, recorte, órbitas e tempos
permanecem idênticos. A renderização estática das duas paletas foi conferida
sobre fundos claro e escuro. A animação colorida publicada ainda depende de
commit e push autorizados pelo usuário.
