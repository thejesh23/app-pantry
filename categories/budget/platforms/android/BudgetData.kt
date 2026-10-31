// Models for assets/budget/data/budget.json from
// `make export PLATFORM=android CATEGORY=budget`, and the money arithmetic a
// budgeting app needs.
//
// Needs the kotlinx.serialization plugin and
// org.jetbrains.kotlinx:kotlinx-serialization-json.
//
// These model the reference data. Transactions, accounts, budgets and goals
// are your app's own data: see categories/budget/BLUEPRINT.md.
//
// Built and tested by `make check-platforms ONLY=android`: it compiles into a
// debug APK and unit tests decode a real export with these models. Not run on
// a device or emulator.

package com.example.budget

import android.content.Context
import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.Json

private val json = Json { ignoreUnknownKeys = true }

@Serializable
data class BudgetData(
    val categories: List<SpendingCategory>,
    val groups: GroupList,
    @SerialName("budget_templates") val budgetTemplates: List<BudgetTemplate>,
    val methods: MethodList,
    val currencies: CurrencyList,
    val frequencies: FrequencyList,
    val recurring: RecurringList,
    val goals: GoalList,
    val palette: Palette,
) {
    /**
     * The category whose keyword appears in [text] as whole words, or null.
     * The longest keyword wins, so "student loan" beats "loan"; on a tie the
     * category listed first wins. Pass [kind] ("expense" or "income") to look
     * only at that kind.
     */
    fun suggestCategory(text: String, kind: String? = null): SpendingCategory? {
        val words = text.lowercase().map { if (it.isLetterOrDigit()) it else ' ' }.joinToString("").split(' ').filter { it.isNotEmpty() }
        val padded = " " + words.joinToString(" ") + " "
        var best: SpendingCategory? = null
        var length = 0
        for (category in categories) {
            if (kind != null && category.kind != kind) continue
            for (keyword in category.keywords) {
                if (keyword.length > length && padded.contains(" $keyword ")) {
                    best = category
                    length = keyword.length
                }
            }
        }
        return best
    }

    /** A template's shares of [income], one amount per allocation, adding up to [income] exactly. */
    fun amounts(template: BudgetTemplate, income: Long): List<Long> = Money.allocate(income, template.allocations.map { it.percent })

    companion object {
        fun decode(text: String): BudgetData = json.decodeFromString(text)

        fun load(context: Context): BudgetData =
            decode(context.assets.open("budget/data/budget.json").bufferedReader().use { it.readText() })
    }
}

/**
 * Amounts are whole numbers of a currency's smallest unit (cents, pence, yen),
 * held as Long. Nothing here uses floating point.
 */
object Money {
    /**
     * Splits [total] in proportion to [weights] so the parts add up to [total] exactly.
     * Each part is rounded down, then the units left over go one each to the
     * parts that lost the most by rounding. `allocate(1000, listOf(1, 1, 1))` is `[334, 333, 333]`.
     */
    fun allocate(total: Long, weights: List<Int>): List<Long> {
        if (total < 0) return allocate(-total, weights).map { -it }  // a refund divides like a payment
        val whole = weights.sum()
        if (whole <= 0) return weights.map { 0L }
        val parts = weights.map { total * it / whole }.toMutableList()
        val lost = weights.map { total * it % whole }
        val order = weights.indices.sortedWith(compareByDescending<Int> { lost[it] }.thenBy { it })
        for (index in order.take((total - parts.sum()).toInt())) parts[index] += 1
        return parts
    }

    /**
     * What an amount paid [timesPerYear] times a year comes to each month,
     * rounded to the nearest unit. An average, for comparing and totalling.
     */
    fun perMonth(amount: Long, timesPerYear: Int): Long =
        if (amount < 0) -perMonth(-amount, timesPerYear) else (amount * timesPerYear * 2 + 12) / 24

    /**
     * 123450 with 2 decimals is "1234.50"; 500 with 0 is "500"; -5 with 2 is "-0.05".
     * Plain digits for export files. To show money to a person, use
     * NumberFormat.getCurrencyInstance with the currency's code.
     */
    fun decimalText(minor: Long, decimals: Int): String {
        val sign = if (minor < 0) "-" else ""
        val digits = kotlin.math.abs(minor).toString().padStart(decimals + 1, '0')
        return if (decimals == 0) sign + digits else sign + digits.dropLast(decimals) + "." + digits.takeLast(decimals)
    }
}

@Serializable
data class SpendingCategory(
    val id: String,
    val name: String,
    val description: String,
    val group: String,
    /** "expense" or "income", the same as its group's. */
    val kind: String,
    /** The name of an icon in the categories icon folder. */
    val icon: String,
    /** Lowercase words and phrases that suggest this category. */
    val keywords: List<String>,
)

@Serializable
data class GroupList(val groups: List<Group>) {
    /** [bucket] is "needs", "wants" or "savings"; income groups have none. [color] is a palette colour id. */
    @Serializable
    data class Group(
        val id: String,
        val name: String,
        val description: String,
        val kind: String,
        val bucket: String? = null,
        val color: String,
        val order: Int,
    )
}

/** [allocations] are shares of take-home pay per group, adding up to 100. [split] is the total per bucket. */
@Serializable
data class BudgetTemplate(
    val id: String,
    val name: String,
    val description: String,
    val method: String? = null,
    val allocations: List<Allocation>,
    val split: List<BucketShare>,
) {
    @Serializable
    data class Allocation(val group: String, val percent: Int)

    @Serializable
    data class BucketShare(val bucket: String, val percent: Int)
}

@Serializable
data class MethodList(val methods: List<Method>) {
    @Serializable
    data class Method(
        val id: String,
        val name: String,
        val summary: String,
        val steps: List<String>,
        val split: List<Part>? = null,
        @SerialName("good_for") val goodFor: String,
        @SerialName("watch_out") val watchOut: String,
    ) {
        @Serializable
        data class Part(val buckets: List<String>, val percent: Int)
    }
}

@Serializable
data class CurrencyList(val currencies: List<Currency>) {
    /** [code] is the ISO 4217 code. [decimals] is the digits in the minor unit: 2 for most, 0 for yen, 3 for dinars. */
    @Serializable
    data class Currency(val id: String, val code: String, val name: String, val symbol: String, val decimals: Int)
}

@Serializable
data class FrequencyList(val frequencies: List<Frequency>) {
    /** [label] reads "every week", for use in a sentence. */
    @Serializable
    data class Frequency(val id: String, val name: String, val label: String, @SerialName("per_year") val perYear: Int)
}

@Serializable
data class RecurringList(val recurring: List<Item>) {
    /** [frequency] is the usual one, as a default. */
    @Serializable
    data class Item(val id: String, val name: String, val category: String, val frequency: String)
}

@Serializable
data class GoalList(val goals: List<Goal>) {
    /** [kind] is "save" or "pay-off". */
    @Serializable
    data class Goal(val id: String, val name: String, val description: String, val kind: String, val tip: String)
}

@Serializable
data class Palette(val colors: List<Entry>) {
    /** [light] is "#RRGGBB" for light backgrounds, [dark] for dark ones. */
    @Serializable
    data class Entry(val id: String, val name: String, val light: String, val dark: String)
}
