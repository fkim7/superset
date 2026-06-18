# Licensed to the Apache Software Foundation (ASF) under one
# or more contributor license agreements.  See the NOTICE file
# distributed with this work for additional information
# regarding copyright ownership.  The ASF licenses this file
# to you under the Apache License, Version 2.0 (the
# "License"); you may not use this file except in compliance
# with the License.  You may obtain a copy of the License at
#
#   http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing,
# software distributed under the License is distributed on an
# "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY
# KIND, either express or implied.  See the License for the
# specific language governing permissions and limitations
# under the License.
"""Unit tests for the examples database startup warning check."""

import logging
from unittest.mock import MagicMock

from superset.initialization import SupersetAppInitializer


def _make_initializer(
    examples_uri: str,
    metadata_uri: str = "postgresql://user:pass@localhost/superset",
) -> SupersetAppInitializer:
    initializer = SupersetAppInitializer.__new__(SupersetAppInitializer)
    app = MagicMock()
    app.config = {
        "SQLALCHEMY_EXAMPLES_URI": examples_uri,
        "SQLALCHEMY_DATABASE_URI": metadata_uri,
    }
    initializer.superset_app = app
    initializer.config = app.config
    return initializer


def test_check_examples_database_warns_on_sqlite(caplog: logging.Handler) -> None:
    """A SQLite examples URI triggers a warning about filesystem exposure."""
    initializer = _make_initializer(
        "sqlite:////home/user/.superset/examples.db?check_same_thread=false"
    )

    with caplog.at_level(logging.WARNING):
        initializer.check_examples_database()

    assert "SQLite" in caplog.text
    assert "security blocklist" in caplog.text


def test_check_examples_database_warns_when_same_as_metadata(
    caplog: logging.Handler,
) -> None:
    """Warn when examples URI matches the metadata URI."""
    shared_uri = "postgresql://user:pass@localhost/superset"
    initializer = _make_initializer(shared_uri, metadata_uri=shared_uri)

    with caplog.at_level(logging.WARNING):
        initializer.check_examples_database()

    assert "same database" in caplog.text
    assert "metadata" in caplog.text


def test_check_examples_database_no_warning_for_separate_postgres(
    caplog: logging.Handler,
) -> None:
    """A non-SQLite examples URI that differs from metadata URI produces no warning."""
    initializer = _make_initializer(
        "postgresql://user:pass@localhost/examples",
        metadata_uri="postgresql://user:pass@localhost/superset",
    )

    with caplog.at_level(logging.WARNING):
        initializer.check_examples_database()

    assert "SQLite" not in caplog.text
    assert "same database" not in caplog.text


def test_check_examples_database_warns_both_sqlite_and_same_uri(
    caplog: logging.Handler,
) -> None:
    """Both warnings fire when examples is SQLite AND matches the metadata URI."""
    shared_uri = "sqlite:////home/user/.superset/superset.db"
    initializer = _make_initializer(shared_uri, metadata_uri=shared_uri)

    with caplog.at_level(logging.WARNING):
        initializer.check_examples_database()

    assert "SQLite" in caplog.text
    assert "same database" in caplog.text
