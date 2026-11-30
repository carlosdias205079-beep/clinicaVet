

| **DOCUMENTO DE REQUISITOS DE SOFTWARE**Sistema de Gestão para Clínica Veterinária — Interligado ao Dicionário de Dados |
| --- |
**1. Identificação do Projeto**

| **Campo** | **Preenchimento** |
| --- | --- |
| **Nome do Sistema** | Sistema de Gestão para Clínica Veterinária |
| **Equipe** | Carlos, Felipe, Sergio, Ana Clara |
| **Artefatos Vinculados** | Dicionário de Dados (tutor, animal, usuario, agendamento, atendimento, vacina, exame, metodo_pagamento, pagamento, servico e atendimento_servico) |
**2. Descrição do Problema e Objetivo**

**Problema Identificado:** Atualmente, muitas clínicas veterinárias enfrentam dificuldades na organização e no gerenciamento de suas atividades, como o controle de consultas, cadastro de animais e tutores, agendamento de atendimentos, histórico médico e gerenciamento de informações. A falta de um sistema centralizado pode causar perda de dados, atrasos, desorganização e dificuldades no atendimento.

**Objetivo do Sistema:** Desenvolver um Sistema de Gestão para Clínica Veterinária que facilite e otimize a administração da clínica, permitindo organizar cadastros de animais e tutores, agendar consultas, registrar atendimentos, acompanhar históricos médicos, controlar vacinas, exames, serviços e pagamentos. Dessa forma, busca-se melhorar a eficiência dos serviços, reduzir erros e proporcionar um atendimento mais rápido, organizado e de qualidade aos clientes e seus animais.

**3. Usuários Envolvidos**

| **Usuário / Perfil** | **Necessidade ou Responsabilidade** | **Entidades Relacionadas** |
| --- | --- | --- |
| **Administrador** | Gerenciar o sistema, cadastrar funcionários, controlar usuários, configurar serviços e métodos de pagamento e acompanhar as atividades da clínica. | usuario, servico, metodo_pagamento, pagamento |
| **Veterinário** | Consultar o histórico dos animais, registrar consultas, diagnósticos, tratamentos, prescrições, vacinas e exames. | atendimento, vacina, exame, animal |
| **Recepcionista** | Responsável pelo cadastro de tutores e animais, agendamento e organização de consultas e registro de pagamentos. | tutor, animal, agendamento, pagamento |
| **Tutor** | Responsável pelo animal, podendo consultar informações (como a carteirinha de saúde) e solicitar agendamentos, caso exista um portal do cliente. | tutor, animal, agendamento, vacina |
**4. Requisitos Funcionais (RF)**

Os requisitos funcionais abaixo contemplam o escopo clínico original (RF01–RF09) e os requisitos complementares (RF10–RF12), adicionados para integrar a gestão de serviços e o controle financeiro já existentes no dicionário de dados:

| **Código** | **Descrição do Requisito Funcional** | **Prioridade** | **Entidades Relacionadas** |
| --- | --- | --- | --- |
| **RF01** | O sistema deverá permitir cadastrar, consultar, editar e gerenciar os dados dos tutores dos animais. | Essencial | tutor |
| **RF02** | O sistema deverá permitir cadastrar animais, armazenando informações como nome, espécie, raça, sexo, idade e tutor responsável. | Essencial | animal, tutor |
| **RF03** | O sistema deverá permitir realizar, consultar, alterar e cancelar agendamentos de consultas veterinárias. | Essencial | agendamento, animal, usuario |
| **RF04** | O sistema deverá permitir que o médico veterinário registre atendimentos, diagnósticos, tratamentos e prescrições dos animais. | Essencial | atendimento, usuario, animal |
| **RF05** | O sistema deverá armazenar e disponibilizar o histórico médico de cada animal, permitindo consultar atendimentos anteriores. | Essencial | atendimento, animal |
| **RF06** | O sistema deverá permitir controlar a vacinação dos animais, registrando vacinas aplicadas, lotes, datas de aplicação e previsão de próximas doses. | Importante | vacina, animal, atendimento |
| **RF07** | O sistema deverá permitir solicitar e consultar exames veterinários vinculados aos animais e atendimentos, acompanhando status e resultados. | Importante | exame, animal, atendimento |
| **RF08** | O sistema deverá disponibilizar um dashboard da clínica com indicadores e acompanhamento de agendamentos, atendimentos e animais cadastrados. | Desejável | agendamento, atendimento, animal |
| **RF09** | O sistema deverá disponibilizar a carteirinha de saúde animal reunindo dados do paciente, tutor responsável e histórico de vacinação. | Importante | animal, tutor, vacina |
| **RF10** | O sistema deverá permitir cadastrar e gerenciar o catálogo de serviços oferecidos pela clínica, incluindo categoria, preço padrão e duração média. | Essencial | servico |
| **RF11** | O sistema deverá permitir registrar os serviços realizados em cada atendimento, calculando quantidades, valores unitários, descontos e valor total. | Essencial | atendimento_servico, atendimento, servico |
| **RF12** | O sistema deverá permitir controlar pagamentos dos atendimentos, métodos de pagamento, parcelamentos, comprovantes e eventuais estornos. | Essencial | pagamento, metodo_pagamento, atendimento, tutor, usuario |
| **RF13** | O sistema deverá permitir que tutores solicitem uma conta pública com perfil Tutor, enquanto a administração de contas e a atribuição de perfis ficam restritas a administradores. | Essencial | usuario, tutor |
**5. Requisitos Não Funcionais (RNF)**

| **Código** | **Descrição do Requisito Não Funcional** | **Como Poderá ser Verificado?** |
| --- | --- | --- |
| **RNF01** | O sistema deverá possuir uma interface intuitiva, simples e de fácil utilização pelos funcionários da clínica. | Realizar testes de usabilidade com usuários, verificando a facilidade de navegação e execução das tarefas. |
| **RNF02** | O sistema deverá garantir a segurança das informações por meio de autenticação, senhas protegidas (hash) e controle de acesso por perfil. | Realizar testes de login, permissões e tentativas de acesso a funcionalidades não autorizadas. |
| **RNF03** | O sistema deverá apresentar tempo de resposta de até 3 segundos para operações comuns, em condições normais de utilização. | Realizar testes de desempenho, medindo o tempo de resposta das principais funcionalidades. |
| **RNF04** | O sistema deverá ser compatível com computadores, tablets e smartphones, funcionando nos principais navegadores web. | Realizar testes de compatibilidade e responsividade em diferentes dispositivos e navegadores. |
**6. Regras de Negócio (RN)**

| **Código** | **Descrição da Regra de Negócio** | **Requisitos** | **Entidades Envolvidas** |
| --- | --- | --- | --- |
| **RN01** | Todo animal cadastrado deverá estar obrigatoriamente vinculado a um tutor responsável. | RF01, RF02 | animal, tutor |
| **RN02** | Um tutor poderá possuir um ou mais animais cadastrados no sistema. | RF01, RF02 | tutor, animal |
| **RN03** | Não será permitido realizar agendamentos para horários em que o médico veterinário já possua outra consulta marcada (evitar conflito de horários). | RF03 | agendamento, usuario |
| **RN04** | Somente médicos veterinários autorizados poderão registrar diagnósticos, tratamentos e prescrições nos históricos dos animais. | RF04, RF05 | usuario, atendimento |
| **RN05** | Todos os pagamentos registrados no sistema devem estar obrigatoriamente vinculados a um atendimento. | RF12 | pagamento, atendimento |
| **RN06** | O valor total do atendimento deve corresponder à soma dos serviços realizados (considerando quantidades e descontos aplicados). | RF11, RF12 | atendimento, atendimento_servico, servico |
| **RN07** | Serviços marcados como inativos no catálogo não podem ser utilizados ou vinculados em novos atendimentos. | RF10, RF11 | servico, atendimento_servico |
| **RN08** | O cadastro público cria somente contas com perfil Tutor. A criação, edição, consulta, exclusão e atribuição de perfis de contas da equipe são restritas a administradores. | RF13 | usuario, tutor |
**7. Matriz de Rastreabilidade: Requisitos × Dicionário de Dados**

Rastreabilidade direta entre os requisitos funcionais e as entidades do modelo relacional:

| **Requisito** | **Funcionalidade** | **Entidades Relacionadas** |
| --- | --- | --- |
| **RF01** | Cadastro e gerenciamento de tutores | tutor |
| **RF02** | Cadastro de animais | animal, tutor |
| **RF03** | Agendamento de consultas | agendamento, animal, usuario |
| **RF04** | Registro de atendimentos clínicos | atendimento, usuario, animal |
| **RF05** | Histórico médico dos animais | atendimento, animal |
| **RF06** | Controle de vacinação | vacina, animal, atendimento |
| **RF07** | Solicitação e consulta de exames | exame, animal, atendimento |
| **RF08** | Dashboard da clínica | agendamento, atendimento, animal |
| **RF09** | Carteirinha de saúde animal | animal, tutor, vacina |
| **RF10** | Cadastro e gerenciamento de serviços | servico |
| **RF11** | Registro dos serviços realizados | atendimento_servico, atendimento, servico |
| **RF12** | Controle de pagamentos | pagamento, metodo_pagamento, atendimento, tutor, usuario |
