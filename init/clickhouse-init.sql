-- Метрики обучения LLM: loss по шагам для каждого эксперимента.
CREATE TABLE IF NOT EXISTS llm_lab.training_loss (
    experiment_id String,
    step UInt32,
    loss Float32,
    timestamp DateTime DEFAULT now(),
    INDEX idx_loss_minmax loss TYPE minmax GRANULARITY 1
) ENGINE = MergeTree()
-- Главный индекс: данные физически лежат отсортированными по (experiment_id, step).
-- experiment_id первым — основной паттерн доступа: "все шаги для одного эксперимента".
ORDER BY (experiment_id, step);

CREATE TABLE IF NOT EXISTS llm_lab.training_accuracy (
    experiment_id String,
    user_id String,
    step UInt32,
    accuracy Float64
) ENGINE = MergeTree()
ORDER BY (experiment_id, step);