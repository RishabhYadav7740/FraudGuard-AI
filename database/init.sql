BEGIN;
CREATE TABLE IF NOT EXISTS transactions (
	id SERIAL NOT NULL, 
	amount FLOAT NOT NULL, 
	type VARCHAR(20) NOT NULL, 
	source VARCHAR(20) NOT NULL, 
	inputs JSON NOT NULL, 
	timestamp TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id)
);
CREATE TABLE IF NOT EXISTS predictions (
	id SERIAL NOT NULL, 
	transaction_id INTEGER NOT NULL, 
	score FLOAT NOT NULL, 
	flagged BOOLEAN NOT NULL, 
	risk VARCHAR(10) NOT NULL, 
	model_version VARCHAR(30) NOT NULL, 
	explanation JSON NOT NULL, 
	timestamp TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (transaction_id), 
	FOREIGN KEY(transaction_id) REFERENCES transactions (id)
);
CREATE TABLE IF NOT EXISTS alerts (
	id SERIAL NOT NULL, 
	prediction_id INTEGER NOT NULL, 
	message VARCHAR(200) NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	created TIMESTAMP WITH TIME ZONE NOT NULL, 
	updated TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (prediction_id), 
	FOREIGN KEY(prediction_id) REFERENCES predictions (id)
);
CREATE INDEX IF NOT EXISTS ix_transactions_amount ON transactions (amount);
CREATE INDEX IF NOT EXISTS ix_transactions_source ON transactions (source);
CREATE INDEX IF NOT EXISTS ix_transactions_timestamp ON transactions (timestamp);
CREATE INDEX IF NOT EXISTS ix_transactions_type ON transactions (type);
CREATE INDEX IF NOT EXISTS ix_predictions_flagged ON predictions (flagged);
CREATE INDEX IF NOT EXISTS ix_predictions_risk ON predictions (risk);
CREATE INDEX IF NOT EXISTS ix_predictions_score ON predictions (score);
CREATE INDEX IF NOT EXISTS ix_alerts_status ON alerts (status);
COMMIT;
