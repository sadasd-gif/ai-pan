package net.xdclass.aipan.miniapp.data.repository

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.longPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map
import net.xdclass.aipan.miniapp.data.model.LoginRequest
import net.xdclass.aipan.miniapp.data.model.RegisterRequest
import net.xdclass.aipan.miniapp.network.RetrofitClient

/**
 * 认证仓库 - 管理用户登录状态和Token
 */
object AuthRepository {

    private val Context.dataStore: DataStore<Preferences> by preferencesDataStore(name = "auth")
    private lateinit var context: Context

    private val KEY_TOKEN = stringPreferencesKey("token")
    private val KEY_ACCOUNT_ID = longPreferencesKey("account_id")
    private val KEY_USERNAME = stringPreferencesKey("username")

    fun init(appContext: Context) {
        context = appContext.applicationContext
    }

    /**
     * 用户注册
     */
    suspend fun register(username: String, password: String): Result<Unit> {
        return try {
            val request = RegisterRequest(username, password)
            val response = RetrofitClient.apiService.register(request)
            
            if (response.isSuccessful && response.body()?.code == 0) {
                Result.success(Unit)
            } else {
                Result.failure(Exception(response.body()?.msg ?: "注册失败"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    /**
     * 用户登录
     */
    suspend fun login(username: String, password: String): Result<Unit> {
        return try {
            val request = LoginRequest(username, password)
            val response = RetrofitClient.apiService.login(request)
            
            if (response.isSuccessful && response.body()?.code == 0) {
                val data = response.body()?.data
                if (data != null) {
                    saveUserInfo(data.token, data.accountId, data.username)
                    Result.success(Unit)
                } else {
                    Result.failure(Exception("登录失败：数据为空"))
                }
            } else {
                Result.failure(Exception(response.body()?.msg ?: "登录失败"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    /**
     * 保存用户信息
     */
    private suspend fun saveUserInfo(token: String, accountId: Long, username: String) {
        context.dataStore.edit { preferences ->
            preferences[KEY_TOKEN] = token
            preferences[KEY_ACCOUNT_ID] = accountId
            preferences[KEY_USERNAME] = username
        }
    }

    /**
     * 获取Token
     */
    fun getToken(): String? {
        return try {
            kotlinx.coroutines.runBlocking {
                context.dataStore.data.map { preferences ->
                    preferences[KEY_TOKEN]
                }.first()
            }
        } catch (e: Exception) {
            null
        }
    }

    /**
     * 获取账户ID
     */
    suspend fun getAccountId(): Long? {
        return context.dataStore.data.map { preferences ->
            preferences[KEY_ACCOUNT_ID]
        }.first()
    }

    /**
     * 获取用户名
     */
    suspend fun getUsername(): String? {
        return context.dataStore.data.map { preferences ->
            preferences[KEY_USERNAME]
        }.first()
    }

    /**
     * 检查是否已登录
     */
    suspend fun isLoggedIn(): Boolean {
        return getToken() != null
    }

    /**
     * 登出
     */
    suspend fun logout() {
        context.dataStore.edit { preferences ->
            preferences.clear()
        }
    }
}