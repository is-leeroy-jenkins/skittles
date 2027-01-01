"""Expose the On-board tools through the documented unique import namespace."""

import sys

from tools import BrowserTools, Error, HostedTools, Provider as ProviderAdapter, ShellTools, ToolSet
from tools import browser, config, errors, hosted, local, providers, registry, workflow
from tools.workflow import GptWorkflow as OpenAIWorkflow

sys.modules[ f'{__name__}.browser' ] = browser
sys.modules[ f'{__name__}.config' ] = config
sys.modules[ f'{__name__}.errors' ] = errors
sys.modules[ f'{__name__}.hosted' ] = hosted
sys.modules[ f'{__name__}.local' ] = local
sys.modules[ f'{__name__}.providers' ] = providers
sys.modules[ f'{__name__}.registry' ] = registry
sys.modules[ f'{__name__}.workflow' ] = workflow

__all__ = [
    'BrowserTools',
    'Error',
    'HostedTools',
    'OpenAIWorkflow',
    'ProviderAdapter',
    'ShellTools',
    'ToolSet',
]
