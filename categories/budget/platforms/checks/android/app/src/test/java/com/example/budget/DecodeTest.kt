package com.example.budget

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class DecodeTest {
    private val data = BudgetData.decode(File("src/main/assets/budget/data/budget.json").readText())
    private val groups = data.groups.groups.associateBy { it.id }

    @Test
    fun decodesTheExport() {
        assertTrue(data.categories.size >= 80)
        assertEquals(20, data.groups.groups.size)
        assertTrue(data.budgetTemplates.size >= 7)
        assertTrue(data.currencies.currencies.size >= 40)
        assertEquals(0, data.currencies.currencies.first { it.id == "jpy" }.decimals)
        assertEquals(3, data.currencies.currencies.first { it.id == "kwd" }.decimals)
        assertEquals(52, data.frequencies.frequencies.first { it.id == "weekly" }.perYear)
        assertNull(groups.getValue("income").bucket)
        assertEquals("needs", groups.getValue("housing").bucket)
        assertNull(data.methods.methods.first { it.id == "zero-based" }.split)
    }

    @Test
    fun dividesMoneyExactly() {
        assertEquals(listOf(50_000L, 30_000L, 20_000L), Money.allocate(100_000, listOf(50, 30, 20)))
        assertEquals(listOf(334L, 333L, 333L), Money.allocate(1000, listOf(1, 1, 1)))
        assertEquals(listOf(125_001L, 75_000L, 50_000L), Money.allocate(250_001, listOf(50, 30, 20)))
        assertEquals(listOf(-334L, -333L, -333L), Money.allocate(-1000, listOf(1, 1, 1)))
        assertEquals(-217L, Money.perMonth(-100, 26))
        assertEquals(listOf(0L, 0L), Money.allocate(0, listOf(1, 2)))
        assertEquals(listOf(0L, 0L), Money.allocate(5, listOf(0, 0)))
        assertEquals(listOf(21_667L, 10_000L, 217L), listOf(Money.perMonth(5000, 52), Money.perMonth(120_000, 1), Money.perMonth(100, 26)))
        assertEquals(listOf("1234.50", "500", "1.234", "-0.05"), listOf(Money.decimalText(123_450, 2), Money.decimalText(500, 0), Money.decimalText(1234, 3), Money.decimalText(-5, 2)))
    }

    @Test
    fun suggestsCategories() {
        val texts = listOf("Electricity bill March", "Coffee with Sam", "Student loan repayment", "Parking ticket", "PARKING - city centre", "xyz")
        assertEquals(listOf("electricity", "coffee", "student-loan", "fines", "parking-tolls", null), texts.map { data.suggestCategory(it)?.id })
        assertEquals("gifts-received", data.suggestCategory("Birthday money from gran", kind = "income")?.id)
        assertNull(data.suggestCategory("gift", kind = "income"))
    }

    @Test
    fun templatesAddUp() {
        val balanced = data.budgetTemplates.first { it.id == "balanced" }
        assertEquals(75_000L, data.amounts(balanced, 300_000).first())
        assertEquals(listOf(50, 30, 20), balanced.split.map { it.percent })
        for (template in data.budgetTemplates) {
            assertEquals(template.id, 100, template.allocations.sumOf { it.percent })
            assertEquals(template.id, 123_457L, data.amounts(template, 123_457).sum())
            for (share in template.split) {
                assertEquals(template.id, share.percent, template.allocations.filter { groups[it.group]?.bucket == share.bucket }.sumOf { it.percent })
            }
        }
    }

    @Test
    fun everyLinkResolves() {
        val colors = data.palette.colors.map { it.id }.toSet()
        val categories = data.categories.map { it.id }.toSet()
        val frequencies = data.frequencies.frequencies.map { it.id }.toSet()
        for (category in data.categories) {
            val group = groups[category.group]
            assertTrue("bad group for ${category.id}", group != null && group.kind == category.kind && group.color in colors)
            assertTrue("no icon for ${category.id}", File("src/main/res/drawable/ic_categories_${category.icon.replace('-', '_')}.xml").exists())
        }
        assertTrue(data.recurring.recurring.all { it.category in categories && it.frequency in frequencies })
    }
}
