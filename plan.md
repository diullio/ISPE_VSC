## Plan: MVP CSV IA com FMEA e Monitoramento

Construir um MVP web em Flask + SQLite + HTML/JS voltado à validação de sistemas computadorizados de IA em contexto BPx, priorizando três eixos: cadastro e classificação do sistema, gestão de risco baseada em FMEA e monitoramento contínuo por importação periódica. A recomendação é começar com uma arquitetura monolítica modular em Flask, mantendo o processamento regulatório e as regras de bloqueio no backend, e usar o frontend apenas para captura, visualização e operação. XAI entra na V1 como evidência documental anexada e rastreada, não como engine de explicabilidade embutida.

**Steps**
1. Fase 1 — Definir a espinha dorsal da aplicação e o domínio regulatório do MVP. Fixar o recorte funcional da V1 em Inventário/Classificação, Intended Use mínimo, FMEA, Monitoramento Contínuo, Alertas, Auditoria e Relatórios básicos. Delimitar explicitamente que treino do modelo, execução do modelo e geração automática de SHAP/LIME ficam fora da V1.
2. Fase 1 — Desenhar a arquitetura do monólito Flask com separação por camadas: rotas/web, serviços de negócio, persistência SQLite e templates HTML/JS. Centralizar regras regulatórias em uma camada de serviços para impedir que validações fiquem espalhadas em views ou JavaScript. Esta fase bloqueia as demais.
3. Fase 1 — Definir autenticação e autorização por papéis com pelo menos quatro perfis: Administrador, Qualidade/CSV, Cientista de Dados e Auditor/Regulatório. Especificar permissões mínimas por fluxo: cadastro/edição, aprovação, encerramento de risco, consulta e auditoria. Esta fase deve ser concluída antes dos fluxos de aprovação e assinatura lógica.
4. Fase 2 — Modelar o banco SQLite com entidades centrais: sistema_ia, versao_modelo, intended_use, requisito_usuario, rastreabilidade, dataset, dataset_split, validacao_execucao, baseline_performance, metrica_monitoramento, alerta_drift, analise_fmea, acao_mitigacao, evidencia_xai, anexo_documental, auditoria_evento e agenda_revisao. Garantir chaves estrangeiras, timestamps, status de ciclo de vida e campos de autoria em todas as entidades auditáveis.
5. Fase 2 — Definir regras de negócio obrigatórias no backend. Regras mínimas: bloquear cadastro/aprovação de sistema LLM ou saída probabilística com criticidade BPx alta sem human-in-the-loop; exigir human-in-the-loop para LLM; impedir aprovação se não houver baseline de performance; exigir FMEA aberto para sistemas críticos; marcar monitoramento em não conformidade quando a performance operacional cair abaixo do limiar da baseline; impedir fechamento de risco sem ação de mitigação ou justificativa formal.
6. Fase 2 — Estruturar o fluxo do módulo de Inventário e Classificação. O formulário deve coletar nome, versão, dono, tipo de algoritmo, natureza da saída, criticidade BPx, descrição do uso pretendido, limitações e autonomia. A submissão deve disparar validações regulatórias síncronas e registrar evento de auditoria.
7. Fase 3 — Implementar o módulo de FMEA como núcleo do MVP. Incluir catálogo inicial de modos de falha: overfitting, data drift, bias, hallucination, decisão baseada em variáveis irrelevantes, degradação de performance, falha de detecção humana, contaminação de dados de teste. Permitir cadastro de efeito, causa, controles atuais, S, P, D em escala 1-10, cálculo automático de RPN, classificação por faixa e plano de mitigação. Associar cada item FMEA ao sistema, à versão do modelo e, quando aplicável, à evidência XAI documental.
8. Fase 3 — Definir a política inicial de classificação do RPN como configuração administrativa. Recomendação para MVP: Baixo até 79, Médio de 80 a 149, Alto a partir de 150. Armazenar as faixas em tabela/configuração para permitir ajuste posterior sem refatoração.
9. Fase 3 — Integrar XAI documental ao FMEA. O fluxo deve permitir anexar relatórios SHAP, LIME, heatmaps ou pareceres técnicos e vinculá-los a um modo de falha, a uma causa raiz ou a uma ação de mitigação. A detectabilidade pode ser recalculada ou revista pelo avaliador com base na presença de evidência XAI aprovada. O sistema deve registrar que a evidência é documental e não gerada internamente.
10. Fase 4 — Implementar o módulo de monitoramento contínuo com ingestão manual/periódica. Permitir importação de métricas operacionais por arquivo ou formulário para cada sistema/versão em produção. Registrar data da medição, tipo de métrica, valor observado, valor baseline, limiar aceitável, conclusão automática e observações do avaliador.
11. Fase 4 — Criar motor de avaliação de drift/desvio no backend. A regra inicial recomendada é comparar a métrica operacional com a baseline aprovada e sinalizar alerta quando ficar abaixo do limite configurado por métrica. Para criticidade BPx alta, o alerta deve abrir um evento de investigação e sugerir revisão do FMEA e revalidação. O motor deve ser extensível para incorporar drift estatístico real em versões futuras.
12. Fase 4 — Implementar agenda de revisão periódica e lifecycle management. O sistema deve permitir definir frequência de revisão, gerar eventos pendentes, mostrar revisões vencidas no dashboard e manter histórico de versões, revalidações e mudanças relevantes. Nesta V1, o PCCP deve ser documental: armazenar protocolo de retreinamento e regra de revalidação, sem orquestrar retreinamento automático.
13. Fase 5 — Projetar o frontend HTML/JS com prioridade para operação e auditoria. Páginas mínimas: dashboard, cadastro de sistema, detalhe do sistema, lista de FMEAs, editor FMEA, monitoramento, alertas, evidências XAI, trilha de auditoria e relatório consolidado. Usar componentes simples e legíveis, com tabelas filtráveis, badges de status, cards de risco e gráficos de tendência para métricas/RPN.
14. Fase 5 — Especificar relatórios mínimos da V1. Incluir Relatório de Gestão de Risco BPx por sistema/versão, extrato de monitoramento contínuo, histórico de alertas e log de auditoria por período. A geração pode iniciar em HTML imprimível e evoluir depois para PDF.
15. Fase 6 — Definir estratégia de validação do próprio software. Planejar testes unitários para regras críticas, testes de integração para cálculo de RPN e bloqueios regulatórios, testes funcionais dos fluxos de aprovação e testes manuais orientados a auditoria. Esta fase depende da conclusão do desenho das regras e dos fluxos.
16. Fase 6 — Planejar roadmap pós-MVP. Itens candidatos: integração real com APIs externas, engine de explicabilidade nativa, assinatura eletrônica forte, versionamento binário de modelos, motor estatístico de drift, notificações por e-mail e migração para PostgreSQL se houver aumento de concorrência e volume.


**Screen map**
1. Tela Dashboard — landing page do sistema com visão executiva por sistema/versão. Deve mostrar KPIs principais, contagem de sistemas por criticidade BPx, riscos altos em aberto, alertas de monitoramento ativos, revisões vencidas e atalhos para cadastro, FMEA e importação de métricas. Componentes sugeridos: cards de status, gráfico de tendência da performance, tabela curta de alertas recentes e lista de tarefas pendentes por papel.
2. Tela Lista de Sistemas — tabela filtrável com nome, versão ativa, tipo de algoritmo, criticidade BPx, autonomia, status de conformidade e último monitoramento. Deve suportar busca, filtro por criticidade/tipo/status e ação rápida para abrir detalhe, editar ou iniciar análise FMEA.
3. Tela Cadastro/Edição de Sistema — formulário principal do módulo de inventário. Blocos: identificação, classificação do algoritmo, natureza da saída, criticidade BPx, uso pretendido, limitações e autonomia. Comportamentos obrigatórios: tornar human-in-the-loop obrigatório para LLM, exibir alerta de bloqueio para BPx alto com saída probabilística/LLM sem revisão humana e salvar rascunho antes de submeter para revisão.
4. Tela Detalhe do Sistema — visão 360 do ativo regulado. Abas sugeridas: Resumo, Intended Use, Baseline, FMEA, Monitoramento, XAI Documental, Auditoria e Revisões. Esta tela é o ponto central de navegação contextual e deve sempre exibir banner com status regulatório do sistema.
5. Tela Baseline e Critérios de Aceitação — captura da linha de base de performance aprovada. Campos para métrica, valor baseline, limiar mínimo aceitável, origem da evidência, data de aprovação e aprovador. Deve sinalizar claramente que sem baseline o sistema não pode ser considerado liberado.
6. Tela Lista de FMEAs — tabela com todos os riscos do sistema/versão, incluindo modo de falha, S, P, D, RPN, classe de risco, status da mitigação e vínculo com evidência XAI. Deve permitir filtros por classe de risco, status e modo de falha, além de ordenação por RPN.
7. Tela Editor FMEA — formulário detalhado da análise de risco. Seções: modo de falha, efeito, causa raiz, controles atuais, S, P, D, cálculo automático de RPN, classificação do risco, decisão do avaliador e ações de mitigação. O cálculo deve ocorrer em tempo real na interface, mas a persistência oficial do RPN fica no backend.
8. Tela Mitigações e Plano de Ação — acompanhamento de ações corretivas/preventivas ligadas ao FMEA. Deve listar responsável, prazo, status, evidências anexadas, impacto esperado no risco e reavaliação do item FMEA após execução.
9. Tela Evidências XAI — repositório documental por sistema e por item FMEA. Deve aceitar upload de PDF, imagem e documento técnico, registrar técnica declarada como SHAP, LIME, heatmap ou parecer técnico, e permitir vincular a evidência a causa raiz, mitigação ou revisão periódica. A interface precisa deixar explícito que a análise é documental e não gerada pela aplicação.
10. Tela Monitoramento Contínuo — painel operacional com importação manual/periódica de métricas e histórico de medições. Deve mostrar baseline versus observado, desvio percentual, status da medição, observações e ação recomendada. Componentes sugeridos: gráfico de linha por métrica, tabela histórica e formulário de importação por CSV ou entrada manual.
11. Tela Alertas e Drift — fila de desvios abertos com severidade, sistema impactado, métrica afetada, data de detecção, recomendação automática e estado da investigação. Deve permitir abrir investigação, vincular a revisão do FMEA e registrar decisão de continuidade, contenção ou revalidação.
12. Tela Agenda de Revisões — calendário ou lista cronológica das revisões periódicas planejadas e vencidas. Cada item deve abrir um checklist simples de revisão com decisão, observações, anexos e vínculo ao histórico de mudanças.
13. Tela Auditoria — consulta do audit trail com filtros por sistema, entidade, usuário, período e tipo de evento. Deve permitir visualizar criação, edição, aprovação, upload de evidência, importação de métrica, geração de alerta e fechamento de ação.
14. Tela Relatório Consolidado BPx — visão imprimível em HTML com resumo do sistema, baseline, riscos FMEA, evidências XAI vinculadas, alertas de monitoramento, ações de mitigação e trilha de auditoria resumida. Esta tela deve servir tanto para leitura operacional quanto para exportação futura.
15. Tela Administração — configuração mínima do MVP. Itens: faixas de RPN, catálogo de modos de falha, perfis/papéis, tipos de métricas monitoradas e periodicidade padrão de revisão. Esta tela é restrita ao perfil Administrador.

**Primary navigation**
- Menu lateral principal: Dashboard, Sistemas, FMEA, Monitoramento, Alertas, Revisões, Auditoria, Relatórios, Administração.
- Navegação contextual dentro do sistema: abas na tela de detalhe para evitar telas soltas e preservar o contexto do ativo regulado.
- Atalhos globais: Novo sistema, Nova análise FMEA, Importar métrica, Gerar relatório.

**Screen flow priorities**
1. Fluxo principal de cadastro e liberação: Dashboard → Lista de Sistemas → Cadastro/Edição → Detalhe do Sistema → Baseline → FMEA → Relatório.
2. Fluxo principal de operação contínua: Dashboard → Monitoramento Contínuo → Alertas e Drift → Detalhe do Sistema → FMEA/Mitigações → Relatório.
3. Fluxo principal de auditoria: Dashboard ou Auditoria → Detalhe do Sistema → Evidências XAI → Auditoria → Relatório Consolidado.

**UX decisions**
- Priorizar leitura regulatória e operacional, com layout sóbrio, claro e orientado a status.
- Exibir criticidade BPx, estado de conformidade e risco atual em todas as telas de detalhe.
- Usar badges e cores apenas para estados regulatórios e risco, evitando poluição visual.
- Exigir confirmação explícita em ações que alterem status regulatório, aprovações e fechamento de risco.


**Wireframes textuais**
1. Dashboard
Header com nome do produto, perfil ativo e ações rápidas. Primeira faixa com cards: sistemas críticos ativos, riscos altos abertos, alertas ativos, revisões vencidas. Segunda faixa com gráfico de tendência de performance por período e gráfico de distribuição de RPN por classe. Terceira faixa com tabela curta de alertas recentes e lista de tarefas pendentes por papel.
2. Lista de Sistemas
Topo com busca, filtros e botão Novo Sistema. Corpo com tabela: nome, versão, tipo de IA, criticidade BPx, human-in-the-loop, status regulatório, último monitoramento, ações. Linha clicável abre o detalhe; ações rápidas permitem editar, abrir FMEA e gerar relatório.
3. Cadastro/Edição de Sistema
Layout em etapas curtas ou blocos empilhados. Bloco 1: identificação. Bloco 2: classificação do algoritmo e natureza da saída. Bloco 3: criticidade BPx e autonomia. Bloco 4: descrição do uso pretendido e limitações. Barra lateral com resumo de conformidade em tempo real mostrando travas regulatórias detectadas. Rodapé com Salvar Rascunho, Submeter para Revisão e Cancelar.
4. Detalhe do Sistema
Cabeçalho com nome, versão, criticidade, status de conformidade, dono e badges de risco/monitoramento. Abaixo, abas: Resumo, Baseline, FMEA, Monitoramento, XAI, Auditoria, Revisões. Na aba Resumo, mostrar visão geral com dados cadastrais, baseline vigente, contagem de FMEAs, último alerta e próximas revisões.
5. Baseline e Critérios de Aceitação
Formulário superior para cadastrar baseline. Abaixo, tabela histórica de versões de baseline aprovadas. Painel lateral com mensagem de bloqueio caso a baseline não exista ou esteja vencida.
6. Lista de FMEAs
Cabeçalho com filtros e botão Nova Análise. Tabela principal com modo de falha, S, P, D, RPN, classe, status, responsável e última atualização. Painel lateral opcional com resumo agregado do risco por sistema.
7. Editor FMEA
Coluna esquerda com campos descritivos: modo de falha, efeito, causa raiz, controles atuais. Coluna direita com S, P, D, cálculo de RPN em destaque, classe automática e decisão do avaliador. Bloco inferior para ações de mitigação, anexos XAI e histórico de reavaliações.
8. Mitigações
Tabela por ação com descrição, responsável, prazo, status, evidência, impacto esperado e botão de reavaliar risco. Linha expandível mostra comentários e trilha de atualização.
9. Evidências XAI
Área de upload com metadados do documento: técnica, versão, origem, autor, data, sistema vinculado e associação com FMEA/mitigação. Lista abaixo com preview, download e status da evidência. Banner fixo explicando que a plataforma apenas registra evidências documentais.
10. Monitoramento Contínuo
Faixa superior com seleção de sistema/versão, período e tipo de métrica. Corpo dividido em gráfico de tendência, formulário de importação/lançamento manual e tabela histórica com baseline, valor observado, desvio e conclusão automática. Badge visual para conformidade operacional.
11. Alertas e Drift
Tabela de fila operacional com criticidade, sistema, métrica, magnitude do desvio, data, status da investigação e ação recomendada. Painel lateral ao selecionar um alerta mostra resumo do sistema, baseline afetada, FMEA relacionado e botões Abrir Investigação, Vincular Mitigação e Encerrar.
12. Agenda de Revisões
Lista cronológica ou calendário simples com revisões futuras, vencidas e concluídas. Cada item abre drawer/modal com checklist: revisar baseline, revisar FMEA, revisar evidências, revisar alertas e registrar decisão.
13. Auditoria
Barra de filtros no topo e tabela detalhada abaixo com timestamp, usuário, entidade, ação, antes/depois resumido e referência do sistema. Link para abrir o contexto completo do evento.
14. Relatório Consolidado BPx
Página HTML organizada em seções impressas: identificação do sistema, uso pretendido, baseline aprovada, riscos FMEA, mitigação, evidências XAI, monitoramento, alertas e auditoria resumida. Topo com botão Imprimir e filtro por versão/período.
15. Administração
Layout em abas para parâmetros globais: Faixas de RPN, Catálogo de Modos de Falha, Tipos de Métrica, Perfis/Papéis e Periodicidade Padrão. Cada aba deve ter edição simples e auditável.

**Route and template map**
1. GET / → dashboard principal. Template: templates/dashboard/index.html. Blueprint sugerido: dashboard.
2. GET /systems → lista de sistemas. Template: templates/systems/list.html. Blueprint: inventory.
3. GET /systems/new e POST /systems → cadastro de sistema. Template: templates/systems/form.html. Blueprint: inventory.
4. GET /systems/<id> → detalhe do sistema. Template: templates/systems/detail.html. Blueprint: inventory.
5. GET /systems/<id>/edit e POST /systems/<id>/edit → edição do sistema. Template: templates/systems/form.html. Blueprint: inventory.
6. GET /systems/<id>/baseline e POST /systems/<id>/baseline → baseline e critérios de aceitação. Template: templates/systems/baseline.html. Blueprint: inventory.
7. GET /systems/<id>/fmea → lista de FMEAs do sistema. Template: templates/fmea/list.html. Blueprint: fmea.
8. GET /systems/<id>/fmea/new e POST /systems/<id>/fmea → criação de FMEA. Template: templates/fmea/form.html. Blueprint: fmea.
9. GET /fmea/<id> → detalhe/edição de FMEA com mitigação. Template: templates/fmea/detail.html. Blueprint: fmea.
10. GET /fmea/<id>/mitigations e POST /fmea/<id>/mitigations → gestão de ações. Template: templates/fmea/mitigations.html. Blueprint: fmea.
11. GET /systems/<id>/xai e POST /systems/<id>/xai → evidências XAI documentais. Template: templates/xai/index.html. Blueprint: xai ou inventory, conforme simplicidade da V1.
12. GET /monitoring → painel global de monitoramento. Template: templates/monitoring/index.html. Blueprint: monitoring.
13. GET /systems/<id>/monitoring → histórico por sistema. Template: templates/monitoring/system.html. Blueprint: monitoring.
14. POST /systems/<id>/monitoring/import → importação manual/periódica de métricas. Endpoint de ação com redirect para templates/monitoring/system.html. Blueprint: monitoring.
15. GET /alerts → fila global de alertas. Template: templates/alerts/list.html. Blueprint: monitoring.
16. GET /alerts/<id> e POST /alerts/<id>/investigate → detalhe e investigação do alerta. Template: templates/alerts/detail.html. Blueprint: monitoring.
17. GET /reviews → agenda de revisões. Template: templates/reviews/index.html. Blueprint: monitoring ou review.
18. GET /reviews/<id> e POST /reviews/<id> → checklist de revisão. Template: templates/reviews/detail.html. Blueprint: monitoring ou review.
19. GET /audit → consulta de auditoria. Template: templates/audit/index.html. Blueprint: audit.
20. GET /reports/systems/<id> → relatório consolidado BPx. Template: templates/reports/system_report.html. Blueprint: reports ou audit.
21. GET /admin → painel administrativo. Template: templates/admin/index.html. Blueprint: admin.
22. GET /admin/rpn-rules, /admin/failure-modes, /admin/metric-types, /admin/roles → configuração mínima do MVP. Templates em templates/admin/. Blueprint: admin.

**Route design decisions**
- Usar rotas aninhadas em /systems/<id>/... para tudo que depende do contexto do sistema e preservar coerência regulatória.
- Manter dashboard, auditoria, relatórios e administração como áreas globais.
- Reutilizar templates de formulário entre criação e edição sempre que a regra regulatória permitir.
- Separar páginas de listagem e detalhe quando houver necessidade de auditoria, filtros pesados ou impressão.

**Template priorities for implementation**
1. base.html e partials de navegação/status.
2. dashboard/index.html.
3. systems/list.html, systems/form.html, systems/detail.html.
4. fmea/list.html, fmea/form.html, fmea/detail.html.
5. monitoring/index.html, monitoring/system.html, alerts/list.html.
6. xai/index.html, audit/index.html, reports/system_report.html.
7. admin/index.html e telas mínimas de configuração.

**Relevant files**
- /home/ds/Documentos/ISPE 2026/Projeto_VSC/plano_projeto.txt — fonte de requisitos regulatórios e funcionais do produto
- /home/ds/Documentos/ISPE 2026/Projeto_VSC/app/__init__.py — bootstrap do Flask, configuração, extensões e registro de blueprints
- /home/ds/Documentos/ISPE 2026/Projeto_VSC/app/models.py — modelo relacional principal do SQLite para sistemas, FMEA, monitoramento, auditoria e anexos
- /home/ds/Documentos/ISPE 2026/Projeto_VSC/app/services/compliance.py — regras regulatórias, bloqueios de criticidade, validações de human-in-the-loop e critérios de liberação
- /home/ds/Documentos/ISPE 2026/Projeto_VSC/app/services/risk.py — cálculo de RPN, classificação de risco, integração entre FMEA e mitigação
- /home/ds/Documentos/ISPE 2026/Projeto_VSC/app/services/monitoring.py — avaliação de baseline versus operação, alertas de drift e agenda de revisão
- /home/ds/Documentos/ISPE 2026/Projeto_VSC/app/routes/inventory.py — fluxos web do inventário e intended use
- /home/ds/Documentos/ISPE 2026/Projeto_VSC/app/routes/fmea.py — fluxos web de análise de risco e mitigação
- /home/ds/Documentos/ISPE 2026/Projeto_VSC/app/routes/monitoring.py — importação de métricas, alertas e dashboards operacionais
- /home/ds/Documentos/ISPE 2026/Projeto_VSC/app/routes/audit.py — consulta da trilha de auditoria e relatórios
- /home/ds/Documentos/ISPE 2026/Projeto_VSC/templates/ — templates HTML das telas operacionais e de auditoria
- /home/ds/Documentos/ISPE 2026/Projeto_VSC/static/js/ — JavaScript para filtros, formulários, tabelas e gráficos do dashboard
- /home/ds/Documentos/ISPE 2026/Projeto_VSC/instance/app.db — banco SQLite da aplicação
- /home/ds/Documentos/ISPE 2026/Projeto_VSC/tests/ — testes unitários, integração e fluxo crítico

**Verification**
1. Validar o modelo de dados cobrindo as cardinalidades entre sistema, versão, FMEA, monitoramento, evidência XAI e auditoria.
2. Executar testes unitários para regras críticas: bloqueio de LLM crítico sem human-in-the-loop, exigência de baseline, cálculo de RPN, classificação de risco e abertura de alerta por degradação.
3. Executar testes de integração dos fluxos: cadastrar sistema crítico, anexar evidência XAI documental, abrir FMEA, importar métrica operacional e gerar alerta.
4. Validar manualmente o dashboard e o relatório consolidado com um cenário de sistema BPx alto e outro BPx médio.
5. Revisar a trilha de auditoria para confirmar registro de criação, edição, aprovação, mitigação, importação de métricas e fechamento de revisão.

**Decisions**
- Escopo da V1: Inventário/Classificação, FMEA e Monitoramento Contínuo, com Intended Use mínimo e auditoria associada.
- Perfis iniciais: Administrador, Qualidade/CSV, Cientista de Dados e Auditor/Regulatório.
- Monitoramento da V1: carga manual/importação periódica, sem integração em tempo real nesta fase.
- XAI da V1: documental, com anexos e rastreabilidade, sem cálculo interno.
- FMEA da V1: escala numérica 1-10 com RPN automático.
- Banco inicial: SQLite, adequado para MVP monolítico com baixa concorrência.

**Further Considerations**
1. Se o produto já nascer com necessidade de múltiplos usuários concorrentes e trilha regulatória mais forte, vale antecipar a troca de SQLite para PostgreSQL antes da implementação.
2. Se houver requisito formal de assinatura eletrônica compatível com 21 CFR Part 11, o fluxo de aprovação deve ser modelado desde o início, não como melhoria posterior.
3. Se o objetivo for demonstrar valor rápido para stakeholders, o melhor recorte de demo é: cadastro de sistema crítico, abertura de FMEA, anexação de XAI documental, importação de métricas e geração automática de alerta e relatório.