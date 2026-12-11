from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Usuario(models.Model):
    PERFIS = (
        ("Administrador", "Administrador"),
        ("Veterinário", "Veterinário"),
        ("Recepcionista", "Recepcionista"),
        ("Tutor", "Tutor"),
    )

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="perfil_clinica")
    nome_completo = models.CharField(max_length=150)
    perfil = models.CharField(max_length=30, choices=PERFIS)
    registro_profissional = models.CharField(max_length=40, blank=True)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return self.nome_completo


class Tutor(models.Model):
    nome_completo = models.CharField(max_length=150)
    cpf = models.CharField(max_length=14, unique=True)
    telefone = models.CharField(max_length=20)
    email = models.EmailField(max_length=150, unique=True, blank=True, null=True)
    endereco = models.CharField(max_length=255, blank=True)
    data_cadastro = models.DateTimeField(auto_now_add=True)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return self.nome_completo


class Animal(models.Model):
    tutor = models.ForeignKey(Tutor, on_delete=models.PROTECT, related_name="animais")
    nome = models.CharField(max_length=100)
    especie = models.CharField(max_length=60)
    raca = models.CharField(max_length=80, blank=True)
    sexo = models.CharField(max_length=20)
    data_nascimento = models.DateField(blank=True, null=True)
    idade_aproximada = models.CharField(max_length=40, blank=True)
    observacoes = models.TextField(blank=True)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.nome} — {self.especie}"


class Agendamento(models.Model):
    STATUS = (
        ("Agendado", "Agendado"),
        ("Confirmado", "Confirmado"),
        ("Concluído", "Concluído"),
        ("Cancelado", "Cancelado"),
        ("Faltou", "Faltou"),
    )

    animal = models.ForeignKey(Animal, on_delete=models.PROTECT)
    veterinario = models.ForeignKey(Usuario, on_delete=models.PROTECT, related_name="agendamentos")
    recepcionista = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name="agendamentos_registrados")
    data_hora_inicio = models.DateTimeField()
    data_hora_fim = models.DateTimeField()
    motivo = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=30, choices=STATUS, default="Agendado")
    observacoes = models.TextField(blank=True)

    class Meta:
        ordering = ["data_hora_inicio"]

    def __str__(self):
        data_hora = timezone.localtime(self.data_hora_inicio)
        return (
            f"{self.animal.tutor.nome_completo} — {self.animal.nome} — "
            f"{self.veterinario.nome_completo} — "
            f"{data_hora:%d/%m/%Y %H:%M}"
        )


class Atendimento(models.Model):
    FINANCEIRO = (
        ("Pendente", "Pendente"),
        ("Parcial", "Parcial"),
        ("Pago", "Pago"),
        ("Estornado", "Estornado"),
    )

    agendamento = models.ForeignKey(Agendamento, on_delete=models.SET_NULL, null=True, blank=True)
    animal = models.ForeignKey(Animal, on_delete=models.PROTECT)
    veterinario = models.ForeignKey(Usuario, on_delete=models.PROTECT)
    data_atendimento = models.DateTimeField(auto_now_add=True)
    diagnostico = models.TextField()
    tratamento = models.TextField(blank=True)
    prescricao = models.TextField(blank=True)
    valor_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status_financeiro = models.CharField(max_length=20, choices=FINANCEIRO, default="Pendente")

    class Meta:
        ordering = ["-data_atendimento"]

    def __str__(self):
        return f"Atendimento {self.pk} — {self.animal.nome}"


class Vacina(models.Model):
    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name="vacinas")
    atendimento = models.ForeignKey(Atendimento, on_delete=models.SET_NULL, null=True, blank=True)
    tipo_vacina = models.CharField(max_length=120)
    data_aplicacao = models.DateField()
    data_proxima_dose = models.DateField(blank=True, null=True)
    lote = models.CharField(max_length=60, blank=True)

    class Meta:
        ordering = ["-data_aplicacao"]

    def __str__(self):
        return f"{self.tipo_vacina} — {self.animal.nome}"


class Exame(models.Model):
    STATUS = (
        ("Solicitado", "Solicitado"),
        ("Em Análise", "Em Análise"),
        ("Concluído", "Concluído"),
        ("Cancelado", "Cancelado"),
    )

    animal = models.ForeignKey(Animal, on_delete=models.CASCADE, related_name="exames")
    atendimento = models.ForeignKey(Atendimento, on_delete=models.SET_NULL, null=True, blank=True)
    tipo_exame = models.CharField(max_length=120)
    data_solicitacao = models.DateField()
    data_resultado = models.DateField(blank=True, null=True)
    resultado = models.TextField(blank=True)
    status = models.CharField(max_length=25, choices=STATUS, default="Solicitado")

    def __str__(self):
        return f"{self.tipo_exame} — {self.animal.nome}"


class MetodoPagamento(models.Model):
    nome = models.CharField(max_length=60, unique=True)
    permite_parcelamento = models.BooleanField(default=False)
    max_parcelas = models.PositiveIntegerField(default=1)
    ativo = models.BooleanField(default=True)

    def __str__(self):
        return self.nome


class Servico(models.Model):
    CATEGORIAS = (
        ("Consulta", "Consulta"),
        ("Vacinação", "Vacinação"),
        ("Exame", "Exame"),
        ("Procedimento", "Procedimento"),
    )

    nome = models.CharField(max_length=120, unique=True)
    descricao = models.CharField(max_length=255, blank=True)
    categoria = models.CharField(max_length=60, choices=CATEGORIAS)
    valor = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    duracao_minutos = models.PositiveIntegerField(blank=True, null=True)
    ativo = models.BooleanField(default=True)
    data_cadastro = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.nome


class AtendimentoServico(models.Model):
    atendimento = models.ForeignKey(Atendimento, on_delete=models.CASCADE, related_name="servicos_realizados")
    servico = models.ForeignKey(Servico, on_delete=models.PROTECT)
    quantidade = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    valor_unitario = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])
    desconto = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    valor_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def save(self, *args, **kwargs):
        if self.servico_id and not self.valor_unitario:
            self.valor_unitario = self.servico.valor
        self.valor_total = (self.valor_unitario * self.quantidade) - self.desconto
        super().save(*args, **kwargs)
        total = sum((item.valor_total for item in self.atendimento.servicos_realizados.all()), 0)
        Atendimento.objects.filter(pk=self.atendimento_id).update(valor_total=total)

    def __str__(self):
        return f"{self.servico.nome} — {self.atendimento_id}"


class Pagamento(models.Model):
    STATUS = (
        ("Pendente", "Pendente"),
        ("Confirmado", "Confirmado"),
        ("Cancelado", "Cancelado"),
        ("Estornado", "Estornado"),
    )

    atendimento = models.ForeignKey(Atendimento, on_delete=models.PROTECT)
    tutor = models.ForeignKey(Tutor, on_delete=models.PROTECT)
    metodo_pagamento = models.ForeignKey(MetodoPagamento, on_delete=models.PROTECT)
    usuario_registro = models.ForeignKey(Usuario, on_delete=models.PROTECT, related_name="pagamentos_registrados")
    valor = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)])
    quantidade_parcelas = models.PositiveIntegerField(default=1)
    data_pagamento = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS, default="Confirmado")
    codigo_comprovante = models.CharField(max_length=60, unique=True, blank=True, null=True)
    justificativa_estorno = models.TextField(blank=True)
    usuario_estorno = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name="pagamentos_estornados")
    data_estorno = models.DateTimeField(blank=True, null=True)

    def __str__(self):
        return f"Pagamento {self.pk} — R$ {self.valor}"
