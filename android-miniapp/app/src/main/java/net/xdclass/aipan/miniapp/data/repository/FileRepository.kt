package net.xdclass.aipan.miniapp.data.repository

import net.xdclass.aipan.miniapp.data.model.*
import net.xdclass.aipan.miniapp.network.RetrofitClient
import okhttp3.MediaType.Companion.toMediaTypeOrNull
import okhttp3.MultipartBody
import okhttp3.RequestBody.Companion.asRequestBody
import okhttp3.RequestBody.Companion.toRequestBody
import java.io.File

/**
 * 文件仓库 - 管理文件相关操作
 */
class FileRepository {

    /**
     * 获取文件列表
     */
    suspend fun getFileList(parentId: Long): Result<List<FileItem>> {
        return try {
            val response = RetrofitClient.apiService.getFileList(parentId)
            if (response.isSuccessful && response.body()?.code == 0) {
                Result.success(response.body()?.data ?: emptyList())
            } else {
                Result.failure(Exception(response.body()?.msg ?: "获取文件列表失败"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    /**
     * 创建文件夹
     */
    suspend fun createFolder(parentId: Long, folderName: String): Result<Unit> {
        return try {
            val request = CreateFolderRequest(parentId, folderName)
            val response = RetrofitClient.apiService.createFolder(request)
            if (response.isSuccessful && response.body()?.code == 0) {
                Result.success(Unit)
            } else {
                Result.failure(Exception(response.body()?.msg ?: "创建文件夹失败"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    /**
     * 重命名文件
     */
    suspend fun renameFile(fileId: Long, newName: String): Result<Unit> {
        return try {
            val request = RenameFileRequest(fileId, newName)
            val response = RetrofitClient.apiService.renameFile(request)
            if (response.isSuccessful && response.body()?.code == 0) {
                Result.success(Unit)
            } else {
                Result.failure(Exception(response.body()?.msg ?: "重命名失败"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    /**
     * 获取文件树
     */
    suspend fun getFolderTree(): Result<List<FolderTreeNode>> {
        return try {
            val response = RetrofitClient.apiService.getFolderTree()
            if (response.isSuccessful && response.body()?.code == 0) {
                Result.success(response.body()?.data ?: emptyList())
            } else {
                Result.failure(Exception(response.body()?.msg ?: "获取文件树失败"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    /**
     * 秒传检测
     */
    suspend fun checkSecondUpload(
        parentId: Long,
        filename: String,
        fileMd5: String,
        totalSize: Long
    ): Result<Boolean> {
        return try {
            val request = SecondUploadRequest(parentId, filename, fileMd5, totalSize)
            val response = RetrofitClient.apiService.secondUpload(request)
            if (response.isSuccessful && response.body()?.code == 0) {
                Result.success(response.body()?.data ?: false)
            } else {
                Result.success(false)
            }
        } catch (e: Exception) {
            Result.success(false)
        }
    }

    /**
     * 普通文件上传
     */
    suspend fun uploadFile(
        parentId: Long,
        file: File,
        fileMd5: String
    ): Result<Unit> {
        return try {
            val requestFile = file.asRequestBody("application/octet-stream".toMediaTypeOrNull())
            val filePart = MultipartBody.Part.createFormData("file", file.name, requestFile)
            
            val parentIdBody = parentId.toString().toRequestBody("text/plain".toMediaTypeOrNull())
            val filenameBody = file.name.toRequestBody("text/plain".toMediaTypeOrNull())
            val md5Body = fileMd5.toRequestBody("text/plain".toMediaTypeOrNull())
            val sizeBody = file.length().toString().toRequestBody("text/plain".toMediaTypeOrNull())

            val response = RetrofitClient.apiService.uploadFile(
                parentIdBody,
                filenameBody,
                md5Body,
                sizeBody,
                filePart
            )

            if (response.isSuccessful && response.body()?.code == 0) {
                Result.success(Unit)
            } else {
                Result.failure(Exception(response.body()?.msg ?: "上传失败"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    /**
     * 移动文件
     */
    suspend fun moveFiles(fileIds: List<Long>, targetParentId: Long): Result<Unit> {
        return try {
            val request = BatchFileRequest(fileIds, targetParentId)
            val response = RetrofitClient.apiService.moveFiles(request)
            if (response.isSuccessful && response.body()?.code == 0) {
                Result.success(Unit)
            } else {
                Result.failure(Exception(response.body()?.msg ?: "移动失败"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    /**
     * 删除文件
     */
    suspend fun deleteFiles(fileIds: List<Long>): Result<Unit> {
        return try {
            val request = BatchFileRequest(fileIds)
            val response = RetrofitClient.apiService.deleteFiles(request)
            if (response.isSuccessful && response.body()?.code == 0) {
                Result.success(Unit)
            } else {
                Result.failure(Exception(response.body()?.msg ?: "删除失败"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    /**
     * 复制文件
     */
    suspend fun copyFiles(fileIds: List<Long>, targetParentId: Long): Result<Unit> {
        return try {
            val request = BatchFileRequest(fileIds, targetParentId)
            val response = RetrofitClient.apiService.copyFiles(request)
            if (response.isSuccessful && response.body()?.code == 0) {
                Result.success(Unit)
            } else {
                Result.failure(Exception(response.body()?.msg ?: "复制失败"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    /**
     * 获取回收站列表
     */
    suspend fun getRecycleList(): Result<List<FileItem>> {
        return try {
            val response = RetrofitClient.apiService.getRecycleList()
            if (response.isSuccessful && response.body()?.code == 0) {
                Result.success(response.body()?.data ?: emptyList())
            } else {
                Result.failure(Exception(response.body()?.msg ?: "获取回收站列表失败"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    /**
     * 恢复文件
     */
    suspend fun restoreFiles(fileIds: List<Long>): Result<Unit> {
        return try {
            val request = BatchFileRequest(fileIds)
            val response = RetrofitClient.apiService.restoreFiles(request)
            if (response.isSuccessful && response.body()?.code == 0) {
                Result.success(Unit)
            } else {
                Result.failure(Exception(response.body()?.msg ?: "恢复失败"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }

    /**
     * 永久删除文件
     */
    suspend fun permanentDeleteFiles(fileIds: List<Long>): Result<Unit> {
        return try {
            val request = BatchFileRequest(fileIds)
            val response = RetrofitClient.apiService.permanentDeleteFiles(request)
            if (response.isSuccessful && response.body()?.code == 0) {
                Result.success(Unit)
            } else {
                Result.failure(Exception(response.body()?.msg ?: "永久删除失败"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    
    /**
     * 获取AI推荐文件（猜你喜欢）
     */
    suspend fun getAIRecommendations(limit: Int = 10): Result<List<FileItem>> {
        return try {
            // 调用AI搜索接口获取推荐
            val response = RetrofitClient.apiService.searchFiles(
                query = "推荐",  // 使用特殊关键词触发推荐算法
                limit = limit
            )
            if (response.isSuccessful && response.body()?.code == 0) {
                Result.success(response.body()?.data ?: emptyList())
            } else {
                Result.failure(Exception(response.body()?.msg ?: "获取推荐失败"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    
    /**
     * 获取相关文档推荐
     */
    suspend fun getRelatedDocuments(fileId: Long, limit: Int = 10): Result<List<FileItem>> {
        return try {
            // 基于文件ID获取相关文档
            val response = RetrofitClient.apiService.searchFiles(
                query = "related:$fileId",  // 使用文件ID查找相关内容
                limit = limit
            )
            if (response.isSuccessful && response.body()?.code == 0) {
                Result.success(response.body()?.data ?: emptyList())
            } else {
                Result.failure(Exception(response.body()?.msg ?: "获取相关文档失败"))
            }
        } catch (e: Exception) {
            Result.failure(e)
        }
    }
    }
}