# SPDX-FileCopyrightText: © 2024 Tiny Tapeout
# SPDX-License-Identifier: Apache-2.0

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge


@cocotb.test()
async def test_counter(dut):
    """Counter: 0 during reset, then +1 per clock, wraps from 255 to 0."""

    # Start a clock with a 10 us period (100 kHz)
    clock = Clock(dut.clk, 10, unit="us")
    #cocotb.start_soon(clock.start())
    cocotb.start_soon(clock.start(start_high=False))

    # Hold reset low for 10 clock cycles
    dut.ena.value = 1
    dut.ui_in.value = 0
    dut.uio_in.value = 0
    dut.rst_n.value = 0
    for _ in range(10):
        await FallingEdge(dut.clk)

    # During reset the count must be 0, and the two-way pins must be listening
    assert dut.uo_out.value == 0, f"during reset uo_out = {dut.uo_out.value}, expected 0"
    assert dut.uio_oe.value == 0, f"uio_oe = {dut.uio_oe.value}, expected 0"

    # Release reset half a cycle before the next rising edge
    dut.rst_n.value = 1

    # After each rising edge, check the count; 300 edges covers the 255 -> 0 wrap
    for n in range(1, 301):
        await FallingEdge(dut.clk)
        expected = n % 256
        assert dut.uo_out.value == expected, f"after {n} clocks uo_out = {dut.uo_out.value}, expected {expected}"

    dut._log.info("Counter counted 1..300 correctly, including the wrap to 0")