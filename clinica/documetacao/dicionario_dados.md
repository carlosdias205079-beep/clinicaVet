**DICIONÁRIO DE DADOS**

**Sistema de Gestão para Clínica Veterinária**

Modelo relacional de entidades, atributos, preços e restrições

Este documento reúne em um único arquivo o dicionário de dados do Sistema de Gestão para Clínica Veterinária. Especifica entidades, campos, tipos de dados, obrigatoriedade, chaves, restrições e regras de integridade para cadastros, agendamentos, histórico clínico, vacinação, exames, serviços e pagamentos.

1. tutor (Tutores dos animais)

Armazena os dados cadastrais e de contato dos responsáveis pelos animais.

| **Campo** | **Tipo de Dados** | **Obrigatório** | **Chave / Restrição** | **Descrição** |
| --- | --- | --- | --- | --- |
| id_tutor | BIGINT / INT | Sim | PK, AUTO_INCREMENT | Identificador único do tutor. |
| nome_completo | VARCHAR(150) | Sim | — | Nome completo do tutor. |
| cpf | CHAR(11) / VARCHAR(14) | Sim | UNIQUE | CPF do tutor. |
| telefone | VARCHAR(20) | Sim | — | Telefone ou WhatsApp para contato. |
| email | VARCHAR(150) | Não | UNIQUE | Endereço de e-mail do tutor. |
| endereco | VARCHAR(255) | Não | — | Endereço completo do tutor. |
| data_cadastro | TIMESTAMP | Sim | DEFAULT CURRENT_TIMESTAMP | Data e hora do registro. |
| ativo | BOOLEAN | Sim | DEFAULT TRUE | Indica se o cadastro está ativo. |
2. animal (Animais / Pacientes)

Registra os animais vinculados obrigatoriamente a um tutor responsável.

| **Campo** | **Tipo de Dados** | **Obrigatório** | **Chave / Restrição** | **Descrição** |
| --- | --- | --- | --- | --- |
| id_animal | BIGINT / INT | Sim | PK, AUTO_INCREMENT | Identificador único do animal. |
| id_tutor | BIGINT / INT | Sim | FK -> tutor(id_tutor) | Tutor responsável pelo animal. |
| nome | VARCHAR(100) | Sim | — | Nome do animal. |
| especie | VARCHAR(60) | Sim | — | Espécie (ex.: Canina, Felina). |
| raca | VARCHAR(80) | Não | — | Raça do animal. |
| sexo | VARCHAR(20) | Sim | — | Sexo do animal (ex.: Macho, Fêmea). |
| data_nascimento | DATE | Não | — | Data de nascimento para registro/cálculo de idade. |
| idade_aproximada | VARCHAR(40) | Não | — | Idade informada ou estimada. |
| observacoes | TEXT | Não | — | Observações gerais ou para carteirinha de saúde. |
| ativo | BOOLEAN | Sim | DEFAULT TRUE | Indica se o registro está ativo. |
3. usuario (Usuários / Funcionários)

Controla autenticação, perfis e permissões dos profissionais e usuários do sistema.

| **Campo** | **Tipo de Dados** | **Obrigatório** | **Chave / Restrição** | **Descrição** |
| --- | --- | --- | --- | --- |
| id_usuario | BIGINT / INT | Sim | PK, AUTO_INCREMENT | Identificador único do usuário. |
| nome_completo | VARCHAR(150) | Sim | — | Nome completo do colaborador ou usuário. |
| email | VARCHAR(150) | Sim | UNIQUE | E-mail de acesso ao sistema. |
| senha_hash | VARCHAR(255) | Sim | — | Senha armazenada de forma segura (hash). |
| perfil | VARCHAR(30) | Sim | CHECK (Administrador, Veterinário, Recepcionista, Tutor) | Perfil de acesso e permissões. |
| registro_profissional | VARCHAR(40) | Não | — | Registro profissional (ex.: CRMV). |
| ativo | BOOLEAN | Sim | DEFAULT TRUE | Indica se o usuário pode acessar o sistema. |
4. agendamento (Agendamentos de consultas)

Gerencia marcações, alterações, conflitos de horário e cancelamentos de consultas veterinárias.

| **Campo** | **Tipo de Dados** | **Obrigatório** | **Chave / Restrição** | **Descrição** |
| --- | --- | --- | --- | --- |
| id_agendamento | BIGINT / INT | Sim | PK, AUTO_INCREMENT | Identificador único do agendamento. |
| id_animal | BIGINT / INT | Sim | FK -> animal(id_animal) | Animal que será atendido. |
| id_veterinario | BIGINT / INT | Sim | FK -> usuario(id_usuario) | Veterinário responsável pelo horário. |
| id_recepcionista | BIGINT / INT | Não | FK -> usuario(id_usuario) | Funcionário que realizou o agendamento. |
| data_hora_inicio | DATETIME | Sim | — | Data e hora previstas para início. |
| data_hora_fim | DATETIME | Sim | — | Data e hora previstas para término. |
| motivo | VARCHAR(255) | Não | — | Motivo ou tipo de consulta solicitada. |
| status | VARCHAR(30) | Sim | CHECK (Agendado, Confirmado, Concluído, Cancelado, Faltou) | Situação atual do agendamento. |
| observacoes | TEXT | Não | — | Notas adicionais do agendamento. |
5. atendimento (Atendimentos clínicos e histórico médico)

Registra consultas realizadas, diagnósticos, tratamentos, prescrições e status financeiro.

| **Campo** | **Tipo de Dados** | **Obrigatório** | **Chave / Restrição** | **Descrição** |
| --- | --- | --- | --- | --- |
| id_atendimento | BIGINT / INT | Sim | PK, AUTO_INCREMENT | Identificador único do atendimento. |
| id_agendamento | BIGINT / INT | Não | FK -> agendamento(id_agendamento) | Agendamento de origem, se aplicável. |
| id_animal | BIGINT / INT | Sim | FK -> animal(id_animal) | Animal atendido. |
| id_veterinario | BIGINT / INT | Sim | FK -> usuario(id_usuario) | Veterinário que registrou o atendimento. |
| data_atendimento | DATETIME | Sim | DEFAULT CURRENT_TIMESTAMP | Data e hora do atendimento. |
| diagnostico | TEXT | Sim | — | Diagnóstico clínico registrado. |
| tratamento | TEXT | Não | — | Conduta ou tratamento indicado. |
| prescricao | TEXT | Não | — | Medicamentos e posologias prescritas. |
| valor_total | DECIMAL(10,2) | Sim | DEFAULT 0.00 | Valor total cobrado pelo atendimento/procedimentos. |
| status_financeiro | VARCHAR(20) | Sim | DEFAULT 'Pendente'; CHECK (Pendente, Parcial, Pago, Estornado) | Estado do pagamento do atendimento. |
6. vacina (Controle de vacinação)

Registra vacinas aplicadas e datas previstas para próximas doses, alimentando o histórico e a carteirinha.

| **Campo** | **Tipo de Dados** | **Obrigatório** | **Chave / Restrição** | **Descrição** |
| --- | --- | --- | --- | --- |
| id_vacina | BIGINT / INT | Sim | PK, AUTO_INCREMENT | Identificador único do registro de vacina. |
| id_animal | BIGINT / INT | Sim | FK -> animal(id_animal) | Animal que recebeu a vacina. |
| id_atendimento | BIGINT / INT | Não | FK -> atendimento(id_atendimento) | Atendimento associado, se houver. |
| tipo_vacina | VARCHAR(120) | Sim | — | Nome ou tipo da vacina aplicada. |
| data_aplicacao | DATE | Sim | — | Data em que a dose foi aplicada. |
| data_proxima_dose | DATE | Não | — | Data prevista para reforço/próxima dose. |
| lote | VARCHAR(60) | Não | — | Lote do imunizante aplicado. |
7. exame (Exames veterinários)

Armazena solicitações, resultados e vínculos de exames ao histórico médico do animal.

| **Campo** | **Tipo de Dados** | **Obrigatório** | **Chave / Restrição** | **Descrição** |
| --- | --- | --- | --- | --- |
| id_exame | BIGINT / INT | Sim | PK, AUTO_INCREMENT | Identificador único do exame. |
| id_animal | BIGINT / INT | Sim | FK -> animal(id_animal) | Animal submetido ao exame. |
| id_atendimento | BIGINT / INT | Não | FK -> atendimento(id_atendimento) | Atendimento em que foi solicitado. |
| tipo_exame | VARCHAR(120) | Sim | — | Tipo ou nome do exame veterinário. |
| data_solicitacao | DATE | Sim | — | Data de solicitação do exame. |
| data_resultado | DATE | Não | — | Data de registro/disponibilização do resultado. |
| resultado | TEXT | Não | — | Descrição ou laudo do resultado. |
| status | VARCHAR(25) | Sim | DEFAULT 'Solicitado'; CHECK (Solicitado, Em Análise, Concluído, Cancelado) | Estado do exame. |
8. metodo_pagamento (Métodos de pagamento configurados)

Permite ao administrador cadastrar, ativar, desativar e definir limites de parcelas.

| **Campo** | **Tipo de Dados** | **Obrigatório** | **Chave / Restrição** | **Descrição** |
| --- | --- | --- | --- | --- |
| id_metodo_pagamento | BIGINT / INT | Sim | PK, AUTO_INCREMENT | Identificador único do método de pagamento. |
| nome | VARCHAR(60) | Sim | UNIQUE | Nome (ex.: Dinheiro, PIX, Cartão de Débito, Cartão de Crédito). |
| permite_parcelamento | BOOLEAN | Sim | DEFAULT FALSE | Indica se aceita pagamento parcelado. |
| max_parcelas | INT | Sim | DEFAULT 1 | Número máximo de parcelas permitido. |
| ativo | BOOLEAN | Sim | DEFAULT TRUE | Indica se está ativo para uso na clínica. |
9. pagamento (Pagamentos, comprovantes e auditoria)

Registra transações financeiras, pagamentos combinados, recibos e controle de estornos.

| **Campo** | **Tipo de Dados** | **Obrigatório** | **Chave / Restrição** | **Descrição** |
| --- | --- | --- | --- | --- |
| id_pagamento | BIGINT / INT | Sim | PK, AUTO_INCREMENT | Identificador único da transação. |
| id_atendimento | BIGINT / INT | Sim | FK -> atendimento(id_atendimento) | Atendimento/consulta vinculado. |
| id_tutor | BIGINT / INT | Sim | FK -> tutor(id_tutor) | Tutor vinculado à transação. |
| id_metodo_pagamento | BIGINT / INT | Sim | FK -> metodo_pagamento(id_metodo_pagamento) | Método utilizado. |
| id_usuario_registro | BIGINT / INT | Sim | FK -> usuario(id_usuario) | Usuário que registrou o pagamento. |
| valor | DECIMAL(10,2) | Sim | CHECK (valor > 0) | Valor pago nesta transação. |
| quantidade_parcelas | INT | Sim | DEFAULT 1 | Quantidade de parcelas (1 para à vista). |
| data_pagamento | DATETIME | Sim | DEFAULT CURRENT_TIMESTAMP | Data e hora da confirmação. |
| status | VARCHAR(20) | Sim | DEFAULT 'Confirmado'; CHECK (Pendente, Confirmado, Cancelado, Estornado) | Estado da transação. |
| codigo_comprovante | VARCHAR(60) | Não | UNIQUE | Código identificador do recibo/comprovante. |
| justificativa_estorno | TEXT | Não | — | Justificativa em caso de cancelamento ou estorno. |
| id_usuario_estorno | BIGINT / INT | Não | FK -> usuario(id_usuario) | Administrador que executou o cancelamento/estorno. |
| data_estorno | DATETIME | Não | — | Data e hora do cancelamento ou estorno. |
10. servico (Cadastro de serviços veterinários)

Armazena os serviços oferecidos pela clínica, seus preços e informações para cobrança.

| **Campo** | **Tipo de Dados** | **Obrigatório** | **Chave / Restrição** | **Descrição** |
| --- | --- | --- | --- | --- |
| id_servico | BIGINT / INT | Sim | PK, AUTO_INCREMENT | Identificador único do serviço. |
| nome | VARCHAR(120) | Sim | UNIQUE | Nome do serviço veterinário. |
| descricao | VARCHAR(255) | Não | — | Descrição do serviço oferecido. |
| categoria | VARCHAR(60) | Sim | CHECK (Consulta, Vacinação, Exame, Procedimento) | Categoria do serviço. |
| valor | DECIMAL(10,2) | Sim | CHECK (valor >= 0) | Preço padrão do serviço. |
| duracao_minutos | INT | Não | CHECK (duracao_minutos > 0) | Tempo médio de realização. |
| ativo | BOOLEAN | Sim | DEFAULT TRUE | Indica se o serviço está disponível. |
| data_cadastro | TIMESTAMP | Sim | DEFAULT CURRENT_TIMESTAMP | Data e hora do cadastro. |
Tabela de preços dos serviços veterinários

Valores ilustrativos para documentação e modelagem. Devem ser ajustados conforme a região, custos e política comercial da clínica.

| **Serviço** | **Categoria** | **Preço sugerido** |
| --- | --- | --- |
| Consulta veterinária geral | Consulta | R$ 120,00 |
| Consulta de retorno | Consulta | R$ 60,00 |
| Consulta de emergência | Consulta | R$ 250,00 |
| Vacinação antirrábica | Vacinação | R$ 80,00 |
| Vacina V8 ou V10 | Vacinação | R$ 100,00 |
| Vacina contra gripe canina | Vacinação | R$ 90,00 |
| Hemograma completo | Exame | R$ 90,00 |
| Exame de fezes | Exame | R$ 60,00 |
| Exame de urina | Exame | R$ 50,00 |
| Ultrassonografia abdominal | Exame | R$ 180,00 |
| Radiografia | Exame | R$ 150,00 |
| Aplicação de medicamento | Procedimento | R$ 35,00 |
| Curativo simples | Procedimento | R$ 50,00 |
| Corte de unhas | Procedimento | R$ 30,00 |
| Limpeza de ouvido | Procedimento | R$ 40,00 |
11. atendimento_servico (Serviços realizados no atendimento)

Entidade associativa entre atendimento e servico. Permite que um atendimento contenha vários serviços, cada um com quantidade, preço aplicado e desconto.

| **Campo** | **Tipo de Dados** | **Obrigatório** | **Chave / Restrição** | **Descrição** |
| --- | --- | --- | --- | --- |
| id_atendimento_servico | BIGINT / INT | Sim | PK, AUTO_INCREMENT | Identificador do registro. |
| id_atendimento | BIGINT / INT | Sim | FK -> atendimento(id_atendimento) | Atendimento relacionado. |
| id_servico | BIGINT / INT | Sim | FK -> servico(id_servico) | Serviço realizado. |
| quantidade | INT | Sim | DEFAULT 1; CHECK (quantidade > 0) | Quantidade de serviços realizados. |
| valor_unitario | DECIMAL(10,2) | Sim | CHECK (valor_unitario >= 0) | Preço aplicado no momento da cobrança. |
| desconto | DECIMAL(10,2) | Sim | DEFAULT 0.00; CHECK (desconto >= 0) | Desconto aplicado ao serviço. |
| valor_total | DECIMAL(10,2) | Sim | — | Valor final após quantidade e desconto. |

