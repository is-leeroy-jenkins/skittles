"""
  ******************************************************************************************
      Assembly:                skittles
      Filename:                __init__.py
      Author:                  Terry D. Eppler
      Created:                 01-01-2027

      Last Modified By:        Terry D. Eppler
      Last Modified On:        01-01-2027
  ******************************************************************************************
  <copyright file='__init__.py' company='Terry D. Eppler'>

         On-board provides reusable tools for application and agent workflows.
         Copyright ©  2026  Terry Eppler

     Permission is hereby granted, free of charge, to any person obtaining a copy
     of this software and associated documentation files (the “Software”),
     to deal in the Software without restriction,
     including without limitation the rights to use, copy, modify, merge, publish,
     distribute, sublicense, and/or sell copies of the Software, and to permit persons
     to whom the Software is furnished to do so, subject to the following conditions:

     The above copyright notice and this permission notice shall be included in all
     copies or substantial portions of the Software.

     THE SOFTWARE IS PROVIDED “AS IS”, WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
     INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A
     PARTICULAR PURPOSE AND NON-INFRINGEMENT.

  </copyright>
  <summary>
    __init__.py — On-board unique import namespace.

    Purpose:
        Expose the application tools through the documented package name while preserving
        the existing internal tools package.
  </summary>
  ******************************************************************************************

"""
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
