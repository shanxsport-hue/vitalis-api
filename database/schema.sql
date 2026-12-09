-- Esquema de referencia generado a partir de los modelos; sin datos personales.
PRAGMA foreign_keys=ON;

CREATE TABLE atenciones (
	id INTEGER NOT NULL, 
	diagnostico TEXT NOT NULL, 
	receta TEXT NOT NULL, 
	fecha_registro DATETIME NOT NULL, 
	cita_id INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (cita_id), 
	FOREIGN KEY(cita_id) REFERENCES citas (id)
);

CREATE TABLE citas (
	id INTEGER NOT NULL, 
	fecha VARCHAR(20) NOT NULL, 
	hora VARCHAR(20) NOT NULL, 
	estado VARCHAR(30) NOT NULL, 
	motivo VARCHAR(200) NOT NULL, 
	paciente_id INTEGER NOT NULL, 
	medico_id INTEGER NOT NULL, 
	consultorio_id INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(paciente_id) REFERENCES pacientes (id), 
	FOREIGN KEY(medico_id) REFERENCES medicos (id), 
	FOREIGN KEY(consultorio_id) REFERENCES consultorios (id)
);

CREATE TABLE consultorios (
	id INTEGER NOT NULL, 
	codigo VARCHAR(30) NOT NULL, 
	piso VARCHAR(30) NOT NULL, 
	equipamiento VARCHAR(200) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (codigo)
);

CREATE TABLE especialidades (
	id INTEGER NOT NULL, 
	nombre VARCHAR(80) NOT NULL, 
	descripcion VARCHAR(200) NOT NULL, 
	activa BOOLEAN NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (nombre)
);

CREATE TABLE medicos (
	id INTEGER NOT NULL, 
	matricula VARCHAR(40) NOT NULL, 
	nombre VARCHAR(100) NOT NULL, 
	horario VARCHAR(100) NOT NULL, 
	usuario_id INTEGER, 
	especialidad_id INTEGER NOT NULL, 
	consultorio_id INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (matricula), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id), 
	FOREIGN KEY(especialidad_id) REFERENCES especialidades (id), 
	FOREIGN KEY(consultorio_id) REFERENCES consultorios (id)
);

CREATE TABLE pacientes (
	id INTEGER NOT NULL, 
	ci VARCHAR(30) NOT NULL, 
	nombre VARCHAR(100) NOT NULL, 
	telefono VARCHAR(30) NOT NULL, 
	fecha_nacimiento VARCHAR(20) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (ci)
);

CREATE TABLE roles (
	id INTEGER NOT NULL, 
	nombre VARCHAR(40) NOT NULL, 
	descripcion VARCHAR(150) NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (nombre)
);

CREATE TABLE usuarios (
	id INTEGER NOT NULL, 
	nombre VARCHAR(100) NOT NULL, 
	email VARCHAR(120) NOT NULL, 
	password_hash VARCHAR(255) NOT NULL, 
	activo BOOLEAN NOT NULL, 
	rol_id INTEGER NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (email), 
	FOREIGN KEY(rol_id) REFERENCES roles (id)
);
