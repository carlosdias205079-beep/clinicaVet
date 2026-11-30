# Paleta de Cores — Aplicativo Web de Clínica Veterinária

Documentação de tokens e diretrizes cromáticas para a interface do aplicativo web veterinário, equilibrando confiança clínica, calma e acolhimento.

## 1. Cores Principais e de Superfície

| Papel / Token | Nome | HEX | RGB | Uso Recomendado |
| :--- | :--- | :--- | :--- | :--- |
| **Primária** (`--color-primary`) | Teal (Verde-azulado) | `#1FA39A` | `rgb(31, 163, 154)` | Botões principais (CTAs), links ativos, ícones em destaque e indicadores positivos |
| **Secundária** (`--color-secondary`) | Dark Slate Blue (Azul-petróleo escuro) | `#2E4A62` | `rgb(46, 74, 98)` | Cabeçalhos, barra de navegação lateral, títulos e textos de alto contraste |
| **Destaque** (`--color-accent`) | Warm Amber (Âmbar quente) | `#F2B84B` | `rgb(242, 184, 75)` | Badges de atenção/status pendente, alertas suaves, favoritos e chamadas secundárias |
| **Superfície Suave** (`--color-surface-mint`) | Soft Mint (Menta suave) | `#7FD1C7` | `rgb(127, 209, 199)` | Cartões informativos leves, tags de categoria e áreas de destaque sutil |
| **Fundo Geral** (`--color-bg-app`) | Ice White (Branco-gelo) | `#F7FBFA` | `rgb(247, 251, 250)` | Plano de fundo principal da aplicação |
| **Fundo de Cartão** (`--color-bg-card`) | Pure White (Branco puro) | `#FFFFFF` | `rgb(255, 255, 255)` | Cartões de consulta, modais, tabelas e formulários |

---

## 2. Tokens CSS (`:root`)

```css
:root {
  /* Marca e Ação */
  --color-primary: #1FA39A;
  --color-primary-hover: #18877F;
  --color-secondary: #2E4A62;
  --color-accent: #F2B84B;

  /* Superfícies e Fundos */
  --color-surface-mint: #7FD1C7;
  --color-bg-app: #F7FBFA;
  --color-bg-card: #FFFFFF;

  /* Tipografia */
  --color-text-primary: #2E4A62;
  --color-text-body: #1E293B;
  --color-text-muted: #64748B;
  --color-border: #E2E8F0;
}
```

---

## 3. Boas Práticas de Aplicação

* **Hierarquia visual:** Utilize `#F7FBFA` como base da tela e `#FFFFFF` para elevar cartões (como próximo agendamento ou histórico do pet) com bordas sutis (`#E2E8F0`).
* **Chamadas para ação (CTAs):** Aplique `#1FA39A` com texto branco (`#FFFFFF`) nos botões principais, como *"Ver Detalhes"* ou *"Agendar Consulta"*.
* **Badges e status:** Utilize `#F2B84B` para sinalizar retornos, lembretes ou agendamentos pendentes; reserve tons de vermelho apenas para alertas críticos e emergências clínicas.
* **Legibilidade:** Prefira `#2E4A62` ou `#1E293B` para textos corridos, prontuários e tabelas, evitando cansaço visual durante o uso prolongado.
